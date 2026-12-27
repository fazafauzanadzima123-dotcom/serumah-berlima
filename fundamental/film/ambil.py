"""Mengunduh perabot, bahan, dan langit CC0 dari Poly Haven ke folder aset/. Dijalankan di server; hasilnya tidak disimpan di repo."""
import json, os, urllib.request, concurrent.futures as C
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'aset')
MODEL = 'wooden_table_02 painted_wooden_chair_01 wall_clock tea_set_01 potted_plant_01 potted_plant_02 potted_plant_04 electric_stove pot_enamel_01 brass_pan_01 wicker_basket_01 painted_wooden_cabinet modern_ceiling_lamp_01 small_lpg_tank jug_01 bananas wooden_cutting_board yellow_onion ceramic_vase_01 plastic_broom wooden_bucket_01 painted_wooden_shelves side_table_01 plastic_monobloc_chair_01 wooden_stool_01 modern_wooden_cabinet wooden_bowl_01'.split()
BAHAN = 'painted_plaster_wall beige_wall_001 wood_table_001 dark_wood rosewood_veneer1 cotton_jersey knitted_fleece rough_linen terry_cloth denim_fabric long_white_tiles kitchen_wood terrazzo_tiles terracotta_floor_tiles grass_ground concrete_floor_worn_001 yellow_plaster'.split()
LANGIT = ['garden_nook', 'suburban_garden']
def ambil(url, p):
    if os.path.exists(p): return
    os.makedirs(os.path.dirname(p), exist_ok=True); r = urllib.request.Request(url, headers={'User-Agent': 'aset-film'})
    for i in range(4):
        try: b = urllib.request.urlopen(r, timeout=60).read(); break
        except OSError:
            if i == 3: raise
    open(p + '.t', 'wb').write(b); os.replace(p + '.t', p)
def berkas(n): return json.load(urllib.request.urlopen(urllib.request.Request('https://api.polyhaven.com/files/' + n, headers={'User-Agent': 'aset-film'}), timeout=60))
def tugas():
    for n in MODEL:
        g = berkas(n)['gltf']['1k']['gltf']; yield g['url'], f'{D}/{n}/{n}.gltf'
        for k, v in g['include'].items(): yield v['url'], f'{D}/{n}/{k}'
    for n in BAHAN:
        f = berkas(n)
        for a, b in (('Diffuse', 'warna'), ('Rough', 'kasar'), ('nor_gl', 'normal')): yield f[a]['1k']['jpg']['url'], f'{D}/bahan/{n}-{b}.jpg'
    for n in LANGIT: yield berkas(n)['hdri']['2k']['hdr']['url'], f'{D}/langit/{n}.hdr'
if __name__ == '__main__':
    with C.ThreadPoolExecutor(12) as e: L = list(e.map(lambda q: ambil(*q), list(tugas())))
    print('aset', len(L), round(sum(os.path.getsize(os.path.join(a, f)) for a, _, c in os.walk(D) for f in c) / 1e6), 'MB')
