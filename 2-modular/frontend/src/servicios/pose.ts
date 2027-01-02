export const ANCHO_MODELO = 640
export const ALTO_MODELO = 480
const CANDIDATOS = 6300

export type Punto = { x: number; y: number; confianza: number }
export type Pose = { confianza: number; puntos: Punto[] }
export type Ajuste = { escala: number; x: number; y: number }

// YOLO11n-pose exportado sin NMS: [1, 56, 6300].
export function mejorPose(datos: ArrayLike<number>, ajuste: Ajuste, umbral = 0.35): Pose | null {
  if (datos.length !== 56 * CANDIDATOS) throw new Error('Salida YOLO inesperada.')
  let indice = -1
  let confianza = umbral
  for (let i = 0; i < CANDIDATOS; i++) {
    const valor = datos[4 * CANDIDATOS + i]
    if (valor > confianza) { confianza = valor; indice = i }
  }
  if (indice < 0) return null
  const puntos = Array.from({ length: 17 }, (_, k) => ({
    x: (datos[(5 + k * 3) * CANDIDATOS + indice] - ajuste.x) / ajuste.escala,
    y: (datos[(6 + k * 3) * CANDIDATOS + indice] - ajuste.y) / ajuste.escala,
    confianza: datos[(7 + k * 3) * CANDIDATOS + indice],
  }))
  return { confianza, puntos }
}

export function ajustarImagen(ancho: number, alto: number): Ajuste {
  const escala = Math.min(ANCHO_MODELO / ancho, ALTO_MODELO / alto)
  return { escala, x: (ANCHO_MODELO - ancho * escala) / 2, y: (ALTO_MODELO - alto * escala) / 2 }
}

