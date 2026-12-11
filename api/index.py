from flask import Flask, jsonify
import requests
from PIL import Image
from io import BytesIO
import random

app = Flask(__name__)

@app.route('/pokemon', methods=['GET'])
def get_pokemon():
    poke_id = random.randint(1, 151)
    url = f"https://pokeapi.co/api/v2/pokemon/{poke_id}"
    
    resp = requests.get(url).json()
    nombre = resp['name'].capitalize()
    
    # Sprite de Pokémon Amarillo (con respaldo por si algún ID no tiene)
    sprites_gen1 = resp['sprites']['versions']['generation-i']['yellow']
    sprite_url = sprites_gen1.get('front_gray') or sprites_gen1.get('front_default')
    
    img_resp = requests.get(sprite_url)
    img = Image.open(BytesIO(img_resp.content)).convert("RGBA")
    
    # Fondo blanco, redimensionar con NEAREST para mantener pixel-art nítido
    fondo = Image.new("RGBA", img.size, "WHITE")
    img_combinada = Image.alpha_composite(fondo, img).convert("L")
    img_resized = img_combinada.resize((56, 56), Image.NEAREST)
    
    # Umbral limpio (sin dithering)
    pixels = list(img_resized.getdata())
    bitmap = []
    byte = 0
    bit_count = 0
    
    for p in pixels:
        bit = 1 if p < 180 else 0  # Píxeles oscuros se encienden en la OLED
        byte = (byte << 1) | bit
        bit_count += 1
        if bit_count == 8:
            bitmap.append(byte)
            byte = 0
            bit_count = 0

    return jsonify({
        "id": poke_id,
        "name": nombre,
        "bitmap": bitmap
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
