import logging
from datetime import datetime

from odoo import http
from odoo.http import request
from odoo.addons.website.controllers.form import WebsiteForm

_logger = logging.getLogger(__name__)

# Only trigger our extra Lead-creation logic when the Form's "Action" is set
# to "Send an E-mail" (Odoo internally targets the "mail.mail" model for that).
TARGET_MODELS = ['mail.mail']

# --- Basic contact fields -> standard crm.lead fields -----------------------
# Each entry lists every known label variant (German production form /
# English staging form) that has been seen as the HTML `name` attribute.
FIRST_NAME_KEYS = ['First Name', 'Vorname']
LAST_NAME_KEYS = ['Last Name', 'Nachname']
CONTACT_FIELD_CANDIDATES = {
    'partner_name': ['Company', 'Firma'],
    'phone': ['Phone', 'Telefon'],
    'street': ['Address', 'Adresse'],
}
# email_from / subject are real mail.mail fields, Odoo uses their technical
# name directly as the `name` attribute (confirmed identical in every test).

# --- Selection fields on crm.lead -------------------------------------------
# Value submitted is the plain display text (e.g. "up to 1 day",
# "Bistro BasicPlus: €9.95 per person per day"). We try to write it as-is;
# if it doesn't match one of the field's valid options, Odoo raises and we
# simply skip that one field instead of failing the whole lead.
SELECTION_FIELD_CANDIDATES = {
    'x_studio_length_of_time': ['Duration', 'Dauer'],
    'x_studio_drinks': ['Drinks (prices excl. VAT)', 'Getränke (Preise zzgl. MwSt)'],
    'x_studio_breakfast': ['Breakfast (prices excl. VAT)', 'Frühstück (Preise zzgl. MwSt)'],
    'x_studio_sandwiches': ['Sandwiches (prices excl. VAT)', 'Belegte Brötchen (Preise zzgl. MwSt)'],
    'x_studio_lunch': ['Lunch (Prices excl. VAT)', 'Mittagessen (Preise zzgl. MwSt)'],
    'x_studio_snacks': ['Snacks (Prices excl. VAT)', 'Snacks (Preise zzgl. MwSt)'],
    'x_studio_cake_buffet': ['Cake Buffet (Prices excl. VAT)', 'Kuchenbuffet (Preise zzgl. MwSt)'],
}

# --- Simple fields (integer / date / text / boolean) ------------------------
SIMPLE_FIELD_CANDIDATES = {
    'x_studio_people_upto': (['Number of People', 'Personen bis'], 'integer'),
    'x_studio_date': (['Date', 'Datum'], 'date'),
    'x_studio_wishes': (['Requests', 'Wünsche'], 'text'),
    'x_studio_privacy_policy': (
        ['I have read and accept the privacy policy.',
         'Ich habe die Datenschutzbestimmungen gelesen und akzeptiere sie.'],
        'boolean',
    ),
    'x_studio_free_advertising': (
        ["Yes, I'm participating.", 'Ja, ich nehme teil.'],
        'boolean',
    ),
}

# --- Many2many fields (checkbox group submitted as ONE comma-joined string,
#     e.g. "Flipchart: €25 per day, Whiteboard: €25 per day") --------------
M2M_FIELD_CANDIDATES = {
    'x_studio_room_equipment_ids': [
        '+ Room equipment (optional) (prices excl. VAT)',
        '+ Raumausstattung (optional) (Preise zzgl. MwSt)',
    ],
    'x_studio_extras_ids': [
        '+ Extras (optional) (prices excl. VAT)',
        '+ Extras (optional) (Preise zzgl. MwSt)',
    ],
}

# Known naming differences between the English website-form label and the
# actual product name stored in product.product (e.g. German base name).
PRODUCT_NAME_ALIASES = {
    'Projector': 'Beamer',
}

# Which product category each many2many field's items should be searched in.
M2M_FIELD_CATEGORY = {
    'x_studio_room_equipment_ids': 'Room Equipment',
    'x_studio_extras_ids': 'Extra',
}

# --- Meal many2one fields (product) + quantity ------------------------------
# These feed the existing `create_automatic_quotations` logic in models.py.
MEAL_PRODUCT_FIELD_CONFIG = {
    'x_studio_drinks': ('x_studio_drinks_id', 'x_studio_drinks_quantity', 'Drinks'),
    'x_studio_breakfast': ('x_studio_breakfast_id', 'x_studio_breakfast_quantity', 'Breakfast'),
    'x_studio_sandwiches': ('x_studio_sandwiches_id', 'x_studio_sandwiches_quantity', 'Sandwiches'),
    'x_studio_lunch': ('x_studio_lunch_id', 'x_studio_lunch_quantity', 'Lunch'),
    'x_studio_snacks': ('x_studio_snacks_id', 'x_studio_snacks_quantity', 'Snacks'),
    'x_studio_cake_buffet': ('x_studio_cake_buffet_id', 'x_studio_cake_buffet_quantity', 'Cake'),
}

# Tier keywords checked in order (longest/most-specific first) to identify
# which pricing tier a submitted option belongs to, independent of word
# order differences between the form label and the real product name.
TIER_KEYWORDS = ['basicplus', 'premium', 'basic']


def _normalize(text):
    return (text or '').strip().lower().replace(' ', '').replace('-', '')


def _resolve_meal_product(env, raw_text, category=None):
    """Resolve a meal selection's descriptive text to the actual
    product.product record in the given category, using the Basic/Premium/
    BasicPlus tier keyword (word-order independent) plus half-day/full-day
    disambiguation when needed."""
    if not raw_text or not category:
        return None

    text_norm = _normalize(raw_text)

    domain = [('categ_id.name', '=ilike', category)]
    candidates = env['product.product'].sudo().search(domain)
    if not candidates:
        return None

    matched_tier = None
    for kw in TIER_KEYWORDS:
        if kw in text_norm:
            matched_tier = kw
            break

    pool = candidates
    if matched_tier:
        tier_pool = [c for c in candidates if matched_tier in _normalize(c.name)]
        if tier_pool:
            pool = tier_pool

    if len(pool) == 1:
        return pool[0]

    if len(pool) > 1:
        prefer_half = 'halfday' in text_norm
        for c in pool:
            dn = _normalize(c.display_name or c.name)
            if prefer_half and 'half' in dn:
                return c
            if not prefer_half and 'half' not in dn:
                return c
        return pool[0]

    return None


def _match_selection_value(env, model_name, field_name, raw_text):
    """Given a raw submitted string, find the best matching technical value
    among the field's own selection options (instead of assuming the raw
    text IS the technical value, which often isn't the case when prices in
    the option label differ slightly from what's hardcoded on the field)."""
    field = env[model_name]._fields.get(field_name)
    if field is None or not hasattr(field, 'selection'):
        return None

    selection = field.selection
    if callable(selection):
        try:
            selection = selection(env[model_name])
        except Exception:
            selection = None
    if not selection:
        return None

    raw_norm = raw_text.strip().lower()

    # 1) exact match against key or label
    for key, label in selection:
        if key.strip().lower() == raw_norm or (label or '').strip().lower() == raw_norm:
            return key

    # 2) partial match: same "product name" prefix (text before the price)
    raw_prefix = raw_norm.split(':')[0].split('(')[0].strip()
    if raw_prefix:
        for key, label in selection:
            label_norm = (label or '').strip().lower()
            label_prefix = label_norm.split(':')[0].split('(')[0].strip()
            if raw_prefix and (raw_prefix == label_prefix or raw_prefix in label_norm or label_prefix in raw_norm):
                return key

    _logger.warning(
        "IVIS: no selection match for field '%s' value '%s'. Available options: %s",
        field_name, raw_text, selection,
    )
    return None


def _pick(form, candidates):
    """Return the first non-empty value found under any of the candidate
    HTML `name` variants."""
    for key in candidates:
        value = form.get(key)
        if value:
            return value
    return None


def _resolve_product_ids(env, raw_value, category_name=None):
    """Turn a comma-joined string like
    "Flipchart: €25 per day, Whiteboard: €25 per day" into a list of
    product.product ids. Tries an EXACT (case-insensitive) match on the
    text before the first ':' first, so e.g. "Flipchart" never wrongly
    matches "Digital Flipchart"; only falls back to substring matching
    (picking the shortest/closest candidate) when no exact match exists."""
    ids = []
    if not raw_value:
        return ids

    domain = [('categ_id.name', '=ilike', category_name)] if category_name else []
    candidates = env['product.product'].sudo().search(domain)
    if not candidates:
        return ids

    cand_prefixes = [
        (c, (c.name or '').split(':')[0].strip().lower())
        for c in candidates
    ]

    for chunk in raw_value.split(','):
        name_part = chunk.split(':')[0].strip()
        if not name_part:
            continue

        search_name = PRODUCT_NAME_ALIASES.get(name_part, name_part).strip().lower()

        matched = None
        for c, c_prefix in cand_prefixes:
            if c_prefix == search_name:
                matched = c
                break

        if not matched:
            substr_matches = [
                c for c, c_prefix in cand_prefixes
                if search_name in c_prefix or c_prefix in search_name
            ]
            if substr_matches:
                matched = min(substr_matches, key=lambda c: len(c.name or ''))

        if matched:
            ids.append(matched.id)
        else:
            _logger.warning(
                "IVIS: could not resolve product for '%s' (tried '%s') in category '%s'",
                name_part, search_name, category_name,
            )
    return ids


class IvisWebsiteFormInherit(WebsiteForm):

    @http.route()
    def website_form(self, model_name, **kwargs):
        # Let Odoo do its normal job first (send the e-mail, etc.). We never
        # want our extra logic to break or replace the existing behaviour.
        response = super().website_form(model_name, **kwargs)

        if model_name in TARGET_MODELS:
            try:
                self._ivis_create_lead_from_form()
            except Exception:
                _logger.exception(
                    "IVIS: failed to auto-create CRM lead from website form submission"
                )

        return response

    def _ivis_create_lead_from_form(self):
        # Use the raw werkzeug MultiDict so repeated `name` values are not
        # silently collapsed.
        form = request.httprequest.form
        env = request.env

        # --- 1) Build the SAFE base values first (never fails) -------------
        vals = {}

        first_name = _pick(form, FIRST_NAME_KEYS)
        last_name = _pick(form, LAST_NAME_KEYS)
        full_name = ' '.join(p for p in [first_name, last_name] if p)
        if full_name:
            vals['contact_name'] = full_name

        for lead_field, candidates in CONTACT_FIELD_CANDIDATES.items():
            value = _pick(form, candidates)
            if value:
                vals[lead_field] = value

        email_from = form.get('email_from')
        if email_from:
            vals['email_from'] = email_from

        subject = form.get('subject')
        if subject:
            vals['name'] = subject
        if not vals.get('name'):
            vals['name'] = vals.get('contact_name') or 'Website Form Lead'

        lead = env['crm.lead'].sudo().create(vals)

        # --- 2) Simple fields (integer / date / text / boolean) ------------
        for field_name, (candidates, field_type) in SIMPLE_FIELD_CANDIDATES.items():
            raw_value = _pick(form, candidates)
            if raw_value in (None, ''):
                continue
            try:
                if field_type == 'boolean':
                    write_value = raw_value.strip().lower() in ('yes', 'on', '1', 'true', 'ja')
                elif field_type == 'integer':
                    digits = ''.join(ch for ch in raw_value if ch.isdigit())
                    if not digits:
                        continue
                    write_value = int(digits)
                elif field_type == 'date':
                    write_value = None
                    for fmt in ('%d.%m.%Y %H:%M:%S', '%d.%m.%Y', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d'):
                        try:
                            write_value = datetime.strptime(raw_value, fmt).date()
                            break
                        except ValueError:
                            continue
                    if write_value is None:
                        _logger.warning("IVIS: could not parse date value '%s'", raw_value)
                        continue
                else:  # text / char
                    write_value = raw_value
                lead.write({field_name: write_value})
            except Exception:
                _logger.exception(
                    "IVIS: failed to set simple field '%s' with value '%s'",
                    field_name, raw_value,
                )

        # --- 3) Selection fields + matching many2one product/quantity ------
        for field_name, candidates in SELECTION_FIELD_CANDIDATES.items():
            raw_value = _pick(form, candidates)
            if not raw_value:
                continue
            try:
                resolved_value = _match_selection_value(env, 'crm.lead', field_name, raw_value)
                if resolved_value is not None:
                    lead.write({field_name: resolved_value})

                if field_name in MEAL_PRODUCT_FIELD_CONFIG:
                    m2o_field, qty_field, category = MEAL_PRODUCT_FIELD_CONFIG[field_name]
                    product = _resolve_meal_product(env, raw_value, category)
                    if product:
                        lead.write({m2o_field: product.id, qty_field: 1})
            except Exception:
                _logger.exception(
                    "IVIS: failed to set selection/product field '%s' with value '%s'",
                    field_name, raw_value,
                )

        # --- 4) Many2many fields (resolve products, then link) -------------
        for field_name, candidates in M2M_FIELD_CANDIDATES.items():
            raw_value = _pick(form, candidates)
            if not raw_value:
                continue
            try:
                category_name = M2M_FIELD_CATEGORY.get(field_name)
                product_ids = _resolve_product_ids(env, raw_value, category_name)
                if product_ids:
                    lead.write({field_name: [(6, 0, product_ids)]})
            except Exception:
                _logger.exception(
                    "IVIS: failed to set many2many field '%s' with value '%s'",
                    field_name, raw_value,
                )
