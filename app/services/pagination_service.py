DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100


def obtener_pagina(valor, por_pagina=DEFAULT_PAGE_SIZE):
    try:
        pagina = int(valor)
    except (TypeError, ValueError):
        pagina = 1

    return max(pagina, 1), min(por_pagina, MAX_PAGE_SIZE)
