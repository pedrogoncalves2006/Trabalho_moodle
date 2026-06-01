import pyautogui
import time

ESPERA = 5

print(f"Você tem {ESPERA} segundos para posicionar o mouse...\n")
time.sleep(ESPERA)
print("Rastreando! Pressione Ctrl+C para sair.\n")

try:
    ultimo = (None, None)
    while True:
        x, y = pyautogui.position()
        if (x, y) != ultimo:
            print(f"X: {x}   Y: {y}")
            ultimo = (x, y)
        time.sleep(0.1)

except KeyboardInterrupt:
    print("\nEncerrado.")