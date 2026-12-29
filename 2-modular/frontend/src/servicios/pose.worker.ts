import * as ort from 'onnxruntime-web/wasm'
import wasm from 'onnxruntime-web/ort-wasm-simd-threaded.wasm?url'
import mjs from 'onnxruntime-web/ort-wasm-simd-threaded.mjs?url'
import { ajustarImagen, ALTO_MODELO, ANCHO_MODELO, mejorPose, type Pose } from './pose'

type Entrada = { tipo: 'iniciar' } | { tipo: 'imagen'; imagen: ImageBitmap }
export type SalidaPose =
  | { tipo: 'listo' }
  | { tipo: 'resultado'; pose: Pose | null; ms: number }
  | { tipo: 'error' }

const canal = self as unknown as {
  onmessage: ((evento: MessageEvent<Entrada>) => void) | null
  postMessage: (mensaje: SalidaPose) => void
}
let sesion: ort.InferenceSession | undefined
let contexto: OffscreenCanvasRenderingContext2D | null = null
const plano = ANCHO_MODELO * ALTO_MODELO
const datos = new Float32Array(3 * plano)

canal.onmessage = async ({ data }) => {
  try {
    if (data.tipo === 'iniciar') {
      ort.env.wasm.numThreads = 1
      ort.env.wasm.wasmPaths = { wasm, mjs }
      contexto = new OffscreenCanvas(ANCHO_MODELO, ALTO_MODELO).getContext('2d', { willReadFrequently: true })
      if (!contexto) throw new Error('Canvas no disponible')
      sesion = await ort.InferenceSession.create('/modelos/yolo11n-pose.onnx', { executionProviders: ['wasm'] })
      canal.postMessage({ tipo: 'listo' })
      return
    }
    const imagen = data.imagen
    try {
      if (!sesion || !contexto) throw new Error('Sesión no disponible')
      const inicio = performance.now()
      const ajuste = ajustarImagen(imagen.width, imagen.height)
      contexto.fillStyle = 'rgb(114,114,114)'
      contexto.fillRect(0, 0, ANCHO_MODELO, ALTO_MODELO)
      contexto.drawImage(imagen, ajuste.x, ajuste.y, imagen.width * ajuste.escala, imagen.height * ajuste.escala)
      const pixeles = contexto.getImageData(0, 0, ANCHO_MODELO, ALTO_MODELO).data
      for (let i = 0; i < plano; i++) {
        datos[i] = pixeles[i * 4] / 255
        datos[plano + i] = pixeles[i * 4 + 1] / 255
        datos[2 * plano + i] = pixeles[i * 4 + 2] / 255
      }
      const resultado = await sesion.run({ [sesion.inputNames[0]]: new ort.Tensor('float32', datos, [1, 3, ALTO_MODELO, ANCHO_MODELO]) })
      const pose = mejorPose(resultado[sesion.outputNames[0]].data as Float32Array, ajuste)
      canal.postMessage({ tipo: 'resultado', pose, ms: Math.round(performance.now() - inicio) })
    } finally {
      imagen.close()
    }
  } catch {
    canal.postMessage({ tipo: 'error' })
  }
}
