# CatBot

Discord bot para buscar y compartir fotos SFW de gatos usando TheCatAPI.

## Configuración local

1. Crea un `.env` (o copia `.env.example`) con:
   ```env
   DISCORD_TOKEN=tu_token
   COMMAND_PREFIX=!
   CAT_API_KEY=opcional_pero_recomendado
   ```
2. Instala dependencias:
   ```bash
   pip install -r requirements.txt
   ```
3. Ejecuta:
   ```bash
   python -m src.bot
   ```

## Uso de comandos
- `!cat` → gato aleatorio.
- `!cat siamese 3` → 3 imágenes de la raza Siamese (máx. 10).
- `!catlist si` → sugiere razas que empiezan por "si".

## Despliegue en Render
- Build Command: `pip install -r requirements.txt`
- Start Command: `python -m src.bot`
- Variables de entorno:
   - `DISCORD_TOKEN`: token del bot (obligatorio)
   - `COMMAND_PREFIX`: prefijo de comandos (ej. `!`)
   - `CAT_API_KEY`: opcional para mejorar el rate limit.

## Notas
- No subas `.env` ni el token al repositorio (ya está en `.gitignore`).
- `requirements.txt` contiene solo las dependencias necesarias.
