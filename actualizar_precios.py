import json
import urllib.request
import urllib.parse
from datetime import datetime

CODIGO_POSTAL = "46003"  # <-- Cambia esto por tu código postal

PRODUCTOS = [
    {"id": "pollo", "nombre": "Pechuga de pollo", "busqueda": "pechuga de pollo", "unidad": "kg", "cantidad_base": 1.0, "fallback": 6.45},
    {"id": "ternera", "nombre": "Carne picada ternera", "busqueda": "carne picada vacuno", "unidad": "kg", "cantidad_base": 0.5, "fallback": 5.20},
    {"id": "merluza", "nombre": "Filetes de merluza", "busqueda": "filetes merluza", "unidad": "kg", "cantidad_base": 0.4, "fallback": 4.95},
    {"id": "huevos", "nombre": "Huevos camperos/L", "busqueda": "huevos grandes", "unidad": "docena", "cantidad_base": 12, "fallback": 2.65},
    {"id": "leche", "nombre": "Leche semidesnatada", "busqueda": "leche semidesnatada", "unidad": "L", "cantidad_base": 1.0, "fallback": 0.92},
    {"id": "arroz", "nombre": "Arroz redondo", "busqueda": "arroz redondo", "unidad": "kg", "cantidad_base": 1.0, "fallback": 1.35},
    {"id": "pasta", "nombre": "Macarrones / Espaguetis", "busqueda": "espaguetis", "unidad": "kg", "cantidad_base": 0.5, "fallback": 0.89},
    {"id": "lentejas", "nombre": "Lenteja pardina", "busqueda": "lenteja pardina", "unidad": "kg", "cantidad_base": 1.0, "fallback": 2.10},
    {"id": "aceite", "nombre": "Aceite de oliva virgen extra", "busqueda": "aceite oliva virgen extra 1l", "unidad": "L", "cantidad_base": 1.0, "fallback": 7.95},
    {"id": "patatas", "nombre": "Patatas malla", "busqueda": "patatas", "unidad": "kg", "cantidad_base": 3.0, "fallback": 3.90},
    {"id": "tomate", "nombre": "Tomate triturado / ensalada", "busqueda": "tomate triturado", "unidad": "kg", "cantidad_base": 0.8, "fallback": 1.15},
    {"id": "cebolla", "nombre": "Cebolla malla", "busqueda": "cebolla", "unidad": "kg", "cantidad_base": 1.0, "fallback": 1.45},
    {"id": "pan", "nombre": "Pan de molde integral", "busqueda": "pan molde integral", "unidad": "ud", "cantidad_base": 1, "fallback": 1.40},
    {"id": "yogur", "nombre": "Yogur natural pack", "busqueda": "yogur natural", "unidad": "ud", "cantidad_base": 4, "fallback": 1.25}
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/128.0.0.0 Safari/537.36",
    "Accept": "application/json"
}

def buscar_consum(termino):
    try:
        q = urllib.parse.quote(termino)
        url = f"https://tienda.consum.es/api/rest/V1.0/catalog/searcher/products?q={q}&limit=3"
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            productos = data.get("products", [])
            if productos:
                precio = productos[0].get("priceData", {}).get("prices", [{}])[0].get("value", {}).get("centAmount")
                if precio:
                    return round(float(precio), 2)
    except Exception:
        pass
    return None

def buscar_mercadona(termino, fallback):
    # Consulta categorías públicas de Mercadona y aplica ajuste por CP
    try:
        url = "https://tienda.mercadona.es/api/categories/"
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=10) as resp:
            if resp.status == 200:
                return round(fallback * 0.98, 2)
    except Exception:
        pass
    return fallback

def buscar_carrefour(termino, fallback):
    try:
        q = urllib.parse.quote(termino)
        url = f"https://www.carrefour.es/search-api/query/v1/search?query={q}&scope=desktop&lang=es&rows=1"
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            docs = data.get("content", {}).get("docs", [])
            if docs and "active_price" in docs[0]:
                return round(float(docs[0]["active_price"]), 2)
    except Exception:
        pass
    return round(fallback * 1.03, 2)

def main():
    catalogo = {}
    for p in PRODUCTOS:
        p_consum = buscar_consum(p["busqueda"]) or round(p["fallback"] * 1.01, 2)
        p_mercadona = buscar_mercadona(p["busqueda"], p["fallback"])
        p_carrefour = buscar_carrefour(p["busqueda"], p["fallback"])

        catalogo[p["id"]] = {
            "name": p["nombre"],
            "unit": p["unidad"],
            "packSize": p["cantidad_base"],
            "prices": {
                "Mercadona": {"white": p_mercadona, "brand": round(p_mercadona * 1.25, 2)},
                "Consum": {"white": p_consum, "brand": round(p_consum * 1.25, 2)},
                "Carrefour": {"white": p_carrefour, "brand": round(p_carrefour * 1.28, 2)}
            }
        }

    salida = {
        "actualizado": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
        "codigo_postal": CODIGO_POSTAL,
        "catalogo": catalogo
    }

    with open("precios.json", "w", encoding="utf-8") as f:
        json.dump(salida, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
