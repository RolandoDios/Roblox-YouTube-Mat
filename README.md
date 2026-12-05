Este es el primer repositorio que publico, uno de mis primeros proyectos terminados con claude.
Agradezco todos sus comentarios
# Roblox/YouTube Mat 🎮📺📚

<p align="center"><img src="docs/demo.gif" width="800" alt="Animación: un ejercicio de sumas con fresas, al acertar aparecen estrellas y confeti; al equivocarse aparece «¡Probemos otro parecido!» y se responde con un teclado de números"></p>

Ejercicios de matemáticas de **1.º y 2.º de primaria** antes de jugar Roblox y, de vez en cuando,
mientras se juega. También incluye **YouTube Guard**, una extensión de Google Chrome que pide
ejercicios antes de ver videos de YouTube.

La idea **no es quitarles la computadora a los niños ni castigarlos**, sino usarla como una herramienta:
el rato que igual van a pasar frente a la pantalla también les sirve para practicar.
<img width="3840" height="2022" alt="image" src="https://github.com/user-attachments/assets/4a9d5ed4-8070-4953-b798-45e78eb46f8b" />

- Ejercicios con dibujos, emojis y números grandes: sumas y restas, contar, grupos iguales, medir con
  regla, contar lados, área con cuadritos, mayor/menor/igual, leer números e incógnitas.
- Al acertar hay estrellas y confeti 🎉. Al equivocarse no hay castigo: prueba con otro ejercicio
  parecido, escribiendo la respuesta con un teclado de números.
- La dificultad sube sola con los aciertos del día.
- Los adultos eligen cuántos ejercicios, cada cuánto y de qué tipo, en una ventana de configuración
  con vista previa.
- Siempre hay un candado 🔒 para que un adulto pueda saltarse los ejercicios (pide una multiplicación).
- No envía información a ningún lado: todo queda en la computadora.

## Descargar e instalar

> Funciona solo en **computadoras con Windows 10 u 11 (64 bits)**. No funciona en tablets ni celulares.

1. Descarga **[RobloxGuard.zip](https://github.com/RolandoDios/Roblox-YouTube-Mat/releases/latest/download/RobloxGuard.zip)**.
2. Haz clic derecho sobre el archivo, elige **«Extraer todo»** y después **«Extraer»**.
3. En la carpeta que se abre, haz doble clic en **`INSTALAR.bat`**.
4. Si aparece el aviso azul «Windows protegió su PC», toca **«Más información»** y después
   **«Ejecutar de todas formas»**.
5. Responde las preguntas. Si falta algo (Python o WebView2, que son gratuitos), el instalador pregunta
   antes de descargarlo de los sitios oficiales. Necesita internet y tarda unos minutos.

Al terminar hay dos íconos en el escritorio (en la computadora el programa se llama «Roblox Guard»): **Roblox Guard** (abre Roblox con los ejercicios) y
**Configurar Roblox Guard**. Para desinstalar: menú Inicio › Roblox Guard › Desinstalar Roblox Guard.

¿No te sientes cómodo con la computadora? Pídele ayuda a ese sobrino o sobrina de confianza que sabe
de estas cosas 😉. Dentro del `.zip` viene un `LEEME.txt` con las mismas instrucciones.

### YouTube (opcional)

1. En Chrome, escribe `chrome://extensions` en la barra de direcciones.
2. Activa el **Modo de desarrollador** (arriba a la derecha).
3. Toca **Cargar descomprimida** y elige la carpeta `extension_youtube`.

## ¿Y para tablet o celular?

Este proyecto es solo para computadoras con Windows, pero la idea es libre: cualquiera puede hacer
algo parecido para tablet o celular. Hoy, con las herramientas de inteligencia artificial, es más fácil
de lo que parece.

## Para quien quiera modificarlo

- Programa de escritorio en Python 3.13 con [pywebview](https://pywebview.flowrl.com/) y psutil
  (`requirements.txt`). Se ejecuta con `python main.py`; la configuración se abre con `python configurar.py`.
- Cada tipo de ejercicio es un archivo en `modules/` (el contrato está en `modules/base.py`). La extensión
  de YouTube tiene una copia en JavaScript de cada uno en `extension_youtube/ejercicios.js`: si cambias
  uno, cambia los dos.
- `previsualizar.html` (se abre con doble clic) muestra cualquier ejercicio en cualquier nivel.
- `instalador/crear_paquete.ps1` arma `RobloxGuard.zip`.

---

Proyecto independiente, sin relación con Roblox Corporation, YouTube ni Google.
