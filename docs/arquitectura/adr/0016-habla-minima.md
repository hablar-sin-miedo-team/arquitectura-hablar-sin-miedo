# ADR-0016: Habla mínima para puntuar una grabación

- **Estado:** propuesta
- **Fecha:** 2026-12-28
- **Carpeta(s) afectadas:** 1-monolito

## Contexto
El [ADR-0010](0010-pesos-de-la-nota.md) solo deja sin puntaje la velocidad cuando no hay
ninguna palabra (`sin_datos`). Al probar la app publicada con un tono de 3 segundos sin voz,
la transcripción devolvió la palabra "Música". Una palabra en medio segundo cuenta como 120
palabras por minuto, así que el informe dio velocidad 100, nota general 100 y "¡Buen ritmo!".

Además, un invitado graba una sola vez y solo puede repetir si su grabación termina en
`error`.

## Decisión
- Para puntuar hacen falta al menos **10 palabras** y **5 segundos** entre el inicio de la
  primera y el fin de la última.
- Si hay palabras pero no alcanzan, la categoría de velocidad es `sin_voz`. Sin ninguna
  palabra sigue siendo `sin_datos`.
- En los dos casos no hay puntaje ni nota: la grabación termina en `error` con el motivo
  "No detectamos tu voz. Revisa el micrófono y graba de nuevo." y el invitado puede volver a
  grabar.

Cambia solo el criterio de "sin datos" del ADR-0010. Los pesos, los puntajes por velocidad y
los niveles siguen igual.

## Alternativas consideradas
- **Dejar la grabación en `listo` sin nota:** es más simple, pero el invitado pierde su único
  intento por un micrófono apagado.
- **Detectar el silencio en el audio antes de transcribir:** no depende de lo que escriba
  Whisper y ahorra cuota, pero hay que procesar el audio en el servidor y un tono o un ruido
  no son silencio.
- **Descartar frases típicas que Whisper inventa ("Música", "Subtítulos..."):** la lista nunca
  está completa y borraría palabras que la persona sí dijo.

## Consecuencias
- Un audio sin voz ya no recibe nota.
- Una exposición real de menos de 10 palabras o de 5 segundos tampoco recibe nota.
- Si Whisper inventa 10 palabras o más repartidas en 5 segundos, todavía se puntúa.
- Un invitado puede subir audios mudos varias veces y gastar cuota de transcripción.
- Los dos mínimos son una primera propuesta, sin fuente que los respalde: hay que ajustarlos
  con grabaciones reales.
- Pendiente: añadir el motivo nuevo a la página «Contrato de la API» de Confluence.
