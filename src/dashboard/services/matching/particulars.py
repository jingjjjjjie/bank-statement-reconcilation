"""Format confirmed supporting evidence for statement particulars."""

from decimal import Decimal, InvalidOperation


def particular(item):
    """Join only known receipt number, payee, description and source amount."""
    number = item.get('document_number') or ' / '.join(item.get('invoice_numbers') or [])
    fields = [f'RECEIPT NO {number}' if number else '', item.get('payee'), item.get('description')]
    value = item.get('amount')
    if value not in (None, ''):
        try:
            amount = Decimal(str(value))
            if amount.is_finite():
                fields.append(format(amount, ',.2f'))
        except InvalidOperation:
            pass
    return ' : '.join(str(value).strip() for value in fields if value and str(value).strip())


def confirmed_particular(bank, items):
    """Use explicit manual wording, otherwise only current approved evidence facts."""
    if bank.get('particular_override') is not None:
        return bank['particular_override']
    if bank['review_status'] != 'approved' or bank['stale']:
        return ''
    return '\n'.join(
        text
        for allocation in (bank['decision'] or {}).get('allocations', [])
        if (text := particular(items[allocation['item_id']]))
    )


def export_particular(bank, items):
    """Fill an empty report description from the original statement row."""
    confirmed = confirmed_particular(bank, items)
    if confirmed.strip():
        return confirmed
    for field in ('narration', 'description', 'details_raw', 'counterparty_raw', 'counterparty'):
        value = (bank.get(field) or '').strip()
        if value:
            return value
    party = ' / '.join(name for name in bank.get('parties', []) if name)
    direction = 'Money received' if bank['direction'] == 'in' else 'Money paid'
    return f"{direction} - {party or bank['transaction_id']} - {bank['currency']} {bank['amount']}"
