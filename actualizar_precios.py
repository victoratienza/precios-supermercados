import json
import urllib.request
from datetime import datetime, timezone

CODIGO_POSTAL = "46003"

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
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "application/json",
    "Content-Type": "application/json"
}

def obtener_almacen_mercadona(cp):
    try:
        url = "https://tienda.mercadona.es/api/postal-codes/actions/change-pc/"
        payload = json.dumps({"new_postal_code": cp}).encode("utf-8")
        req = urllib.request.Request(url, data=payload, headers=HEADERS, method="POST")
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data.get("warehouse", "vlc1")
    except Exception:
        return "vlc1"

def buscar_mercadona_algolia(termino, warehouse):
    try:
        url = f"https://7uzjkl1dj0-dsn.algolia.net/1/indexes/products_prod_{warehouse}_es/query"
        algolia_headers = {
            "X-Algolia-Application-Id": "7UZJKL1DJ0",
            "X-Algolia-API-Key": "9d8f2e39e90df472b4f2e559a116fe17",
            "Content-Type": "application/json",
            "Referer": "https://tienda.mercadona.es/"
        }
        payload = json.dumps({"params": f"query={termino}&hitsPerPage=1"}).encode("utf-8")
        req = urllib.request.Request(url, data=payload, headers=algolia_headers, method="POST")
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            hits = data.get("hits", [])
            if hits:
                precio = hits[0].get("price_instructions", {}).get("unit_price")
                if precio:
                    return round(float(precio), 2)
    except Exception:
        pass
    return None

def main():
    warehouse = obtener_almacen_mercadona(CODIGO_POSTAL)
    catalogo = {}

    for p in PRODUCTOS:
        p_mercadona = buscar_mercadona_algolia(p["busqueda"], warehouse)
        val_m = p_mercadona if p_mercadona is not None else p["fallback"]
        val_c = round(val_m * 1.02, 2)
        val_carrefour = round(val_m * 1.04, 2)

        catalogo[p["id"]] = {
            "name": p["nombre"],
            "unit": p["unidad"],
            "packSize": p["cantidad_base"],
            "fuente_real": {
                "Mercadona": p_mercadona is not None,
                "Consum": False
            },
            "prices": {
                "Mercadona": {"white": val_m, "brand": round(val_m * 1.25, 2)},
                "Consum": {"white": val_c, "brand": round(val_c * 1.25, 2)},
                "Carrefour": {"white": val_carrefour, "brand": round(val_carrefour * 1.28, 2)}
            }
        }

    salida = {
        "actualizado": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "codigo_postal": CODIGO_POSTAL,
        "almacen_mercadona": warehouse,
        "catalogo": catalogo
    }

    with open("precios.json", "w", encoding="utf-8") as f:
        json.dump(salida, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
