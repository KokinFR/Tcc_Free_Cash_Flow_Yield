from decimal import Decimal

fco = Decimal('553.791')
capex = Decimal('352.751')
valor_de_mercado = Decimal('1930.564')

fcf = fco - capex
fcf_yield = (fcf / valor_de_mercado) * 100