import cv2
import numpy as np
from pdf2image import convert_from_path

# ==============================
# CONFIGURAÇÕES
# ==============================
PDF_PATH = "pagina_059.pdf"  # caminho do PDF
DPI = 300  # qualidade da conversão

# ==============================
# CONVERTE PDF → IMAGEM
# ==============================
pages = convert_from_path(PDF_PATH, dpi=DPI)
image_pil = pages[0]  # usa apenas a primeira página

# PIL → OpenCV (BGR)
image = cv2.cvtColor(np.array(image_pil), cv2.COLOR_RGB2BGR)

# Redimensiona se for muito grande (opcional)
MAX_WIDTH = 1200
if image.shape[1] > MAX_WIDTH:
    scale = MAX_WIDTH / image.shape[1]
    image = cv2.resize(image, None, fx=scale, fy=scale)


# ==============================
# CALLBACK VAZIO (OBRIGATÓRIO)
# ==============================
def nothing(x):
    pass


# ==============================
# JANELAS E TRACKBARS
# ==============================
cv2.namedWindow("Original", cv2.WINDOW_NORMAL)
cv2.namedWindow("Mascara", cv2.WINDOW_NORMAL)
cv2.namedWindow("Controles", cv2.WINDOW_NORMAL)

# Lower HSV
cv2.createTrackbar("Lower H", "Controles", 0, 179, nothing)  # 004
cv2.createTrackbar("Lower S", "Controles", 0, 255, nothing)  # 150
cv2.createTrackbar("Lower V", "Controles", 0, 255, nothing)  # 178

# Upper HSV
cv2.createTrackbar("Upper H", "Controles", 179, 179, nothing)
cv2.createTrackbar("Upper S", "Controles", 255, 255, nothing)
cv2.createTrackbar("Upper V", "Controles", 255, 255, nothing)

# ==============================
# LOOP PRINCIPAL
# ==============================
while True:
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

    lh = cv2.getTrackbarPos("Lower H", "Controles")
    ls = cv2.getTrackbarPos("Lower S", "Controles")
    lv = cv2.getTrackbarPos("Lower V", "Controles")

    uh = cv2.getTrackbarPos("Upper H", "Controles")
    us = cv2.getTrackbarPos("Upper S", "Controles")
    uv = cv2.getTrackbarPos("Upper V", "Controles")

    lower = np.array([lh, ls, lv])
    upper = np.array([uh, us, uv])

    mask = cv2.inRange(hsv, lower, upper)

    cv2.imshow("Original", image)
    cv2.imshow("Mascara", mask)

    key = cv2.waitKey(1) & 0xFF
    if key == 27:  # ESC
        break

cv2.destroyAllWindows()

print("\nIntervalo HSV final:")
print(f"Lower HSV = {lower}")
print(f"Upper HSV = {upper}")
