def total(precos):
    soma = sum(precos)
    if soma > 100:
        soma = round(soma * 0.9, 2)
    return soma
