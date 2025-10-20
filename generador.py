import random

def generar_transaccion():
    tipos = ['PAYMENT', 'DEBIT', 'TRANSFER', 'CASH_OUT']
    min = 0
    max = 500000

    tipo = random.choice(tipos)

    if tipo == "CASH_OUT":
        oldbalanceOrg = random.randint(min, max)
        amount = random.randint(min, max)
        newbalanceOrig = oldbalanceOrg - amount
        oldbalanceDest = 0
        newbalanceDest = 0
    else:
        oldbalanceOrg = random.randint(min, max)
        amount = random.randint(min, max)
        newbalanceOrig = oldbalanceOrg - amount
        oldbalanceDest = random.randint(min, max)
        newbalanceDest = oldbalanceDest + amount

    if newbalanceOrig < 0:
        newbalanceOrig = 0

    transaccion = {
        'type': tipo,
        'amount': amount,
        'oldbalanceOrg': oldbalanceOrg,
        'newbalanceOrig': newbalanceOrig,
        'oldbalanceDest': oldbalanceDest,
        'newbalanceDest': newbalanceDest
    }

    return transaccion
