# Predicciones de fútbol — guía de instalación

Esta carpeta contiene todo lo necesario para tener una web que cada noche
calcula predicciones de los partidos del día siguiente. Sigue estos pasos
en orden, no hace falta saber programar.

## Lo que vas a tener al final

- Una cuenta gratuita en API-Football que te da datos de partidos.
- Un repositorio en GitHub con estos archivos.
- Una tarea programada (GitHub Actions) que cada noche actualiza los datos.
- Una web pública (GitHub Pages) que muestra esos datos.

---

## Paso 1 — Consigue tu clave de API-Football

1. Ve a https://dashboard.api-football.com/register y crea una cuenta
   gratuita (no pide tarjeta de crédito).
2. Una vez dentro, en el panel principal verás tu **API-KEY**. Cópiala,
   la necesitarás en el paso 4.
3. El plan gratuito te da 100 peticiones al día. El script de este
   proyecto está pensado para no pasarse de ahí si sigues con 1-2 ligas.

## Paso 2 — Crea tu cuenta de GitHub (si no tienes una)

1. Ve a https://github.com/signup y crea una cuenta gratuita.

## Paso 3 — Crea el repositorio y sube estos archivos

1. En GitHub, pulsa el botón **+** arriba a la derecha → **New repository**.
2. Ponle un nombre, por ejemplo `predicciones-futbol`. Déjalo en **Public**
   (necesario para que GitHub Pages sea gratis). Pulsa **Create repository**.
3. En la página del repositorio recién creado, pulsa **uploading an existing
   file** (o el botón **Add file → Upload files**).
4. Arrastra ahí dentro **todos los archivos y carpetas** de este proyecto
   (manteniendo la estructura de carpetas: `.github`, `scripts`, `docs`,
   `requirements.txt`). GitHub respeta las carpetas si arrastras la
   estructura completa desde tu ordenador.
5. Pulsa **Commit changes** al final de la página.

## Paso 4 — Guarda tu clave de API de forma segura

Nunca pongas tu clave directamente en el código. La guardamos como "secreto"
de GitHub:

1. En tu repositorio, ve a **Settings → Secrets and variables → Actions**.
2. Pulsa **New repository secret**.
3. Name: `API_FOOTBALL_KEY`
4. Value: pega aquí tu clave del paso 1.
5. Pulsa **Add secret**.

## Paso 5 — Activa GitHub Pages (la web)

1. Ve a **Settings → Pages**.
2. En "Source", elige **Deploy from a branch**.
3. En "Branch", elige `main` y la carpeta `/docs`. Pulsa **Save**.
4. GitHub te dará una dirección parecida a
   `https://tu-usuario.github.io/predicciones-futbol/`. Esa es tu web.
   Puede tardar 1-2 minutos en estar disponible la primera vez.

## Paso 6 — Prueba la tarea nocturna manualmente

No hace falta esperar a la noche para comprobar que funciona:

1. Ve a la pestaña **Actions** de tu repositorio.
2. Pulsa en el workflow **Generar predicciones nocturnas**.
3. Pulsa **Run workflow → Run workflow**.
4. Espera medio minuto y recarga la página. Si el círculo se pone verde,
   ha funcionado. Si se pone rojo, pulsa encima para ver el error
   (normalmente es la clave de API mal copiada).
5. Entra en tu web (paso 5) y deberías ver ya los partidos.

A partir de aquí, el workflow se ejecuta solo cada noche a las 23:00 UTC
(de madrugada hora española) sin que tengas que hacer nada.

---

## Cómo personalizar las ligas

Abre `scripts/generar_predicciones.py` directamente en GitHub (clic en el
archivo → icono del lápiz para editar) y cambia la lista `LIGAS` al
principio del archivo. Necesitas el "id" de cada liga, que puedes buscar
en el panel de API-Football (sección Leagues) o pidiéndomelo a mí si me
dices qué competición quieres añadir.

## Si te quedas sin peticiones gratis

Si tienes muchas ligas o partidos, puedes:
- Reducir `MAXIMO_PARTIDOS` en el script.
- Poner `CALCULAR_CORNERS = False` (la estimación de córners es lo que
  más peticiones gasta).
- O pasar a un plan de pago de API-Football, desde 19$/mes.

## Añadir un dominio propio (opcional, más adelante)

Cuando quieras un nombre propio (ej. `mispredicciones.com`) en vez de la
dirección `github.io`:
1. Compra el dominio en cualquier registrador (Namecheap, IONOS...).
2. En **Settings → Pages → Custom domain**, escribe tu dominio.
3. En el panel de tu registrador, añade los registros DNS que GitHub te
   indique. Tarda unas horas en propagarse.
