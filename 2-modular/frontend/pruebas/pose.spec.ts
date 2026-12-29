import { expect, test } from '@playwright/test'
import { ajustarImagen, mejorPose } from '../src/servicios/pose'

test('YOLO descarta detecciones débiles y convierte los puntos a la imagen original', () => {
  const candidatos = 6300
  const salida = new Float32Array(56 * candidatos)
  const ajuste = ajustarImagen(1280, 720)
  expect(ajuste).toEqual({ escala: 0.5, x: 0, y: 60 })
  expect(mejorPose(salida, ajuste)).toBeNull()
  const indice = 12
  salida[4 * candidatos + indice] = 0.9
  salida[5 * candidatos + indice] = 100
  salida[6 * candidatos + indice] = 160
  salida[7 * candidatos + indice] = 0.8
  const pose = mejorPose(salida, ajuste)
  expect(pose?.puntos).toHaveLength(17)
  expect(pose?.puntos[0]).toMatchObject({ x: 200, y: 200 })
  expect(() => mejorPose([], ajuste)).toThrow('Salida YOLO inesperada')
})

