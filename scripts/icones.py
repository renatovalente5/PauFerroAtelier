#!/usr/bin/env python3
"""Favicons e imagem de partilha, feitos a partir do logótipo do cliente.

Não se redesenha nada: o monograma "PF" sai do próprio ficheiro que o atelier
usa. A 16 px o selo inteiro — círculo, legenda em volta, ramo de loureiro e a
assinatura "WOOD WORKING" — fica uma mancha ilegível; o monograma sozinho
lê-se no separador do browser.

O "PF" vai INTEIRO e com a grossura do logótipo (o Renato, 29 dez 2026: os
ícones têm de ser os devidos, ao centro e sem cortes). Até aí ia com os pés
cortados, o traço engrossado e uma moldura à volta. Se o voltares a recortar,
vê-o em grande: a 32 px um corte não se nota.

Tinta escura sobre branco, e não o contrário: a 16 px um traço branco fino
sobre fundo escuro esbate-se.
"""
import pathlib
from PIL import Image, ImageChops, ImageDraw

RAIZ = pathlib.Path(__file__).resolve().parent.parent
IMG = RAIZ / 'assets/img'
TINTA = (28, 26, 24)
PAPEL = (255, 255, 255)

# Onde está o "PF" no logótipo (1182x895 px). O contorno solta-o da linha
# ondulada nos dois sítios onde ela entra e sai: na perna do P e na ponta da
# barra do meio do F.
ZONA = [(520, 255), (800, 255), (800, 305), (718, 360), (718, 410), (660, 540),
        (425, 540), (425, 490), (450, 435), (459, 422), (465, 401), (480, 350)]


def extrair_monograma():
    tinta = ImageChops.invert(Image.open(RAIZ / '_fonte/originais/logo.jpg').convert('L'))
    zona = Image.new('L', tinta.size, 0)
    ImageDraw.Draw(zona).polygon(ZONA, fill=255)
    alfa = ImageChops.multiply(tinta, zona)
    return alfa.crop(alfa.point(lambda v: 255 if v > 60 else 0).getbbox())


MONO = extrair_monograma()


def quadrado(lado, cabe, raio=None):
    """O monograma ao centro, a ocupar `cabe` da largura, num quadrado branco."""
    escala = lado * cabe / MONO.width
    alfa = MONO.resize((round(MONO.width * escala), round(MONO.height * escala)), Image.LANCZOS)
    icone = Image.new('RGBA', (lado, lado), PAPEL + (255,))
    cor = Image.new('RGBA', alfa.size, TINTA + (255,))
    cor.putalpha(alfa)
    icone.alpha_composite(cor, ((lado - alfa.width) // 2, (lado - alfa.height) // 2))
    if raio:
        grande = Image.new('L', (lado * 8, lado * 8), 0)
        ImageDraw.Draw(grande).rounded_rectangle((0, 0, lado * 8 - 1, lado * 8 - 1), radius=raio * lado * 8, fill=255)
        icone.putalpha(grande.resize((lado, lado), Image.LANCZOS))
    return icone


# 96 px, e não 512: o Google recomenda um favicon múltiplo de 48 px para o
# mostrar nos resultados, e 96 chega para isso. O de 512 pesava 39 KB em cada
# página para desenhar um quadrado de 16.
# O do iPhone leva o fundo cheio e mais folga: é o iPhone que arredonda os cantos.
quadrado(180, 0.76).convert('RGB').save(IMG / 'apple-touch-icon.png', optimize=True)
quadrado(96, 0.92, 0.2).save(IMG / 'favicon-96.png', optimize=True)
quadrado(32, 0.92, 0.2).save(IMG / 'favicon-32.png', optimize=True)
for n in ('apple-touch-icon', 'favicon-96', 'favicon-32'):
    print(f'{n}.png {(IMG / (n + ".png")).stat().st_size / 1024:.1f} KB')

# ---------------------------------------------------------------- partilha
# 1200x630 é a medida que o WhatsApp, o Facebook e o LinkedIn recortam sem
# cortar. Fotografia real da peça + véu escuro + logótipo claro: no telemóvel a
# pré-visualização é pequena, e sem o véu o logótipo desaparecia na madeira.
foto = Image.open(RAIZ / 'assets/pecas/mesa-jantar-rio-azul/01-1600.jpg').convert('RGB')
alvo = (1200, 630)
r = max(alvo[0] / foto.width, alvo[1] / foto.height)
foto = foto.resize((round(foto.width * r), round(foto.height * r)), Image.LANCZOS)
# Recorta em cima e não ao centro: o que interessa na pré-visualização é o
# tampo com o rio de resina, não o tapete. A fracção é baixa porque a
# fotografia de origem já vem cortada em `data/pecas` — se um dia se mexer
# nesse corte, é preciso confirmar aqui outra vez.
esq = (foto.width - alvo[0]) // 2
topo = min(max(0, round(foto.height * 0.12)), foto.height - alvo[1])
og = foto.crop((esq, topo, esq + alvo[0], topo + alvo[1]))

veu = Image.new('RGBA', alvo, (0, 0, 0, 0))
d = ImageDraw.Draw(veu)
for y in range(alvo[1]):
    d.line([(0, y), (alvo[0], y)], fill=(20, 18, 16, int(120 + 95 * (y / alvo[1]))))
og = Image.alpha_composite(og.convert('RGBA'), veu)

claro = Image.open(IMG / 'logo-claro.png').convert('RGBA')
lw = 470
claro = claro.resize((lw, round(claro.height * lw / claro.width)), Image.LANCZOS)
og.alpha_composite(claro, ((alvo[0] - lw) // 2, (alvo[1] - claro.height) // 2 - 12))

og.convert('RGB').save(IMG / 'og.jpg', quality=88, optimize=True, progressive=True)
print('og.jpg', og.size, (IMG / 'og.jpg').stat().st_size // 1024, 'KB')
