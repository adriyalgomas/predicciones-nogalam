"""
generar_predicciones.py
------------------------
Este script se ejecuta cada noche (mediante GitHub Actions) y hace lo siguiente:

1. Consulta los partidos del dia siguiente para las ligas configuradas.
2. Para cada partido, pide a la API su prediccion de ganador y de goles.
3. Calcula una estimacion propia de corners, basada en la media de corners
   de los ultimos partidos de cada equipo (la API no da una prediccion de
   corners ya hecha, asi que la calculamos nosotros).
4. Guarda todo en docs/data.json, que es el archivo que lee la pagina web.

No hace falta que entiendas cada linea para usarlo: lo unico que normalmente
vas a querer tocar es la seccion "CONFIGURACION" de aqui abajo.
"""

import json
import os
from datetime import datetime, timedelta, timezone

import requests

# ============================================================
# CONFIGURACION - esto es lo que puedes querer cambiar
# ============================================================

# Ligas que quieres seguir. "id" y "season" son los que usa API-Football.
# Puedes buscar el id de cualquier liga en https://dashboard.api-football.com
# (seccion "Leagues"). "season" es el anyo en que empieza la temporada
# (ej: la Liga 2025/26 es season=2025).
LIGAS = [
    {"id": 1, "season": 2026, "nombre": "Mundial 2026"},
    # {"id": 140, "season": 2025, "nombre": "La Liga"},
    # {"id": 2, "season": 2025, "nombre": "Champions League"},
]

# Cuantos partidos como maximo procesamos cada noche. Esto existe para no
# gastar todas las peticiones gratuitas del dia (el plan free da 100/dia).
MAXIMO_PARTIDOS = 15

# Si quieres tambien la estimacion de corners (consume mas peticiones,
# porque hay que mirar el historial de cada equipo). Ponlo en False si
# te quedas corto de peticiones.
CALCULAR_CORNERS = True

# Cuantos partidos anteriores de cada equipo miramos para la media de corners.
PARTIDOS_HISTORICOS_CORNERS = 3

# ============================================================
# A PARTIR DE AQUI YA NO HACE FALTA TOCAR NADA
# ============================================================

API_KEY = os.environ.get("API_FOOTBALL_KEY")
BASE_URL = "https://v3.football.api-sports.io"
HEADERS = {"x-apisports-key": API_KEY}

# Guardamos aqui la media de corners de cada equipo para no pedirla dos veces
cache_corners = {}


def pedir(endpoint, parametros):
    """Hace una peticion GET a la API y devuelve la lista de resultados."""
    respuesta = requests.get(f"{BASE_URL}/{endpoint}", headers=HEADERS, params=parametros, timeout=20)
    respuesta.raise_for_status()
    datos = respuesta.json()
    errores = datos.get("errors")
    if errores:
        print(f"Aviso de la API en '{endpoint}': {errores}")
    return datos.get("response", [])


def fecha_de_manana():
    """Fecha de manana en formato YYYY-MM-DD (la API trabaja en UTC)."""
    manana = datetime.now(timezone.utc) + timedelta(days=1)
    return manana.strftime("%Y-%m-%d")


def obtener_partidos(fecha):
    """Trae los partidos del dia indicado para todas las ligas configuradas."""
    partidos = []
    for liga in LIGAS:
        resultado = pedir("fixtures", {
            "date": fecha,
            "league": liga["id"],
            "season": liga["season"],
        })
       print(f"{liga['nombre']}: {len(resultado)} partidos encontrados para el {fecha}")
        for partido in resultado:
            partido["_liga_nombre"] = liga["nombre"]
            partidos.append(partido)
    return partidos[:MAXIMO_PARTIDOS]


def obtener_prediccion_api(fixture_id):
    """Pide a la API su prediccion de ganador y de goles para un partido."""
    resultado = pedir("predictions", {"fixture": fixture_id})
    if not resultado:
        return None
    return resultado[0]


def media_corners_equipo(team_id):
    """
    Calcula la media de corners a favor de un equipo en sus ultimos partidos.
    Se guarda en cache para no repetir peticiones si el equipo aparece
    en mas de un partido del listado.
    """
    if team_id in cache_corners:
        return cache_corners[team_id]

    partidos_previos = pedir("fixtures", {
        "team": team_id,
        "last": PARTIDOS_HISTORICOS_CORNERS,
    })

    valores = []
    for partido in partidos_previos:
        fixture_id = partido["fixture"]["id"]
        estadisticas = pedir("fixtures/statistics", {"fixture": fixture_id})
        for bloque in estadisticas:
            if bloque["team"]["id"] != team_id:
                continue
            for item in bloque["statistics"]:
                if item["type"] == "Corner Kicks" and item["value"] is not None:
                    valores.append(int(item["value"]))

    media = round(sum(valores) / len(valores), 1) if valores else None
    cache_corners[team_id] = media
    return media


def construir_prediccion(partido):
    """Junta la prediccion de la API con nuestra propia estimacion de corners."""
    fixture_id = partido["fixture"]["id"]
    equipo_local = partido["teams"]["home"]
    equipo_visitante = partido["teams"]["away"]

    prediccion_api = obtener_prediccion_api(fixture_id)

    resultado = {
        "id": fixture_id,
        "liga": partido["_liga_nombre"],
        "fecha_hora": partido["fixture"]["date"],
        "equipo_local": equipo_local["name"],
        "escudo_local": equipo_local["logo"],
        "equipo_visitante": equipo_visitante["name"],
        "escudo_visitante": equipo_visitante["logo"],
        "prediccion_ganador": None,
        "probabilidad_local": None,
        "probabilidad_empate": None,
        "probabilidad_visitante": None,
        "goles_consejo": None,
        "corners_estimados": None,
    }

    if prediccion_api:
        pred = prediccion_api.get("predictions", {})
        porcentajes = pred.get("percent", {})
        resultado["prediccion_ganador"] = pred.get("winner", {}).get("name")
        resultado["probabilidad_local"] = porcentajes.get("home")
        resultado["probabilidad_empate"] = porcentajes.get("draw")
        resultado["probabilidad_visitante"] = porcentajes.get("away")
        resultado["goles_consejo"] = pred.get("advice")

    if CALCULAR_CORNERS:
        media_local = media_corners_equipo(equipo_local["id"])
        media_visitante = media_corners_equipo(equipo_visitante["id"])
        if media_local is not None and media_visitante is not None:
            resultado["corners_estimados"] = round(media_local + media_visitante, 1)

    return resultado


def main():
    if not API_KEY:
        raise SystemExit("Falta la variable de entorno API_FOOTBALL_KEY")

    fecha = fecha_de_manana()
    partidos = obtener_partidos(fecha)

    predicciones = []
    for partido in partidos:
        try:
            predicciones.append(construir_prediccion(partido))
        except Exception as error:
            print(f"Aviso: no se pudo procesar un partido ({error})")

    salida = {
        "generado_en": datetime.now(timezone.utc).isoformat(),
        "fecha_partidos": fecha,
        "partidos": predicciones,
    }

    ruta_salida = os.path.join(os.path.dirname(__file__), "..", "docs", "data.json")
    with open(ruta_salida, "w", encoding="utf-8") as f:
        json.dump(salida, f, ensure_ascii=False, indent=2)

    print(f"Listo: {len(predicciones)} partidos guardados en data.json")


if __name__ == "__main__":
    main()
