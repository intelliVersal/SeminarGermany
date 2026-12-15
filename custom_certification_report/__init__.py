from . import models


def post_init_hook(env):
    """Backfill certification numbers for certificates already earned before
    this module introduced sequential numbering, so that every existing
    certificate also gets a unique, sequential number (350, 351, 352, ...)
    instead of the old shared static "0000000219".

    Ordered by create_date so the earliest certificates get the lowest
    numbers, keeping the sequence meaningful.
    """
    UserInput = env['survey.user_input']
    Sequence = env['ir.sequence']

    already_certified = UserInput.search(
        [
            ('survey_id.certification', '=', True),
            ('scoring_success', '=', True),
            ('certification_number', '=', False),
        ],
        order='create_date asc, id asc',
    )
    for user_input in already_certified:
        user_input.certification_number = Sequence.next_by_code(
            'survey.user_input.certification'
        )
