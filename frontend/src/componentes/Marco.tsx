// Responsable: Cristian Cruz · Estructura común de las pantallas, según los wireframes de Figma.
// - W01–W05 (cuenta): pantalla partida; a la izquierda la marca, a la derecha el formulario (W01).
// - W06 en adelante (aplicación): barra superior azul con navegación, aviso académico y
//   menú de usuario (W06, W17); el contenido va en tarjetas sobre fondo gris.
import type { ReactNode } from 'react'

import { BarraSuperior } from './BarraSuperior'

interface Props {
  codigo: string
  titulo: string
  subtitulo?: string
  /** Tarjeta más ancha para pantallas con imagen (fase 3: presentación del caso). */
  ancho?: boolean
  children: ReactNode
}

/** Las pantallas de cuenta (W01–W05) y la de configuración no llevan la barra de la aplicación. */
export function esPantallaDeCuenta(codigo: string): boolean {
  const numero = /^W(\d{2})/.exec(codigo)
  return !numero || Number(numero[1]) <= 5
}

export function Marco({ codigo, titulo, subtitulo, ancho = false, children }: Props) {
  if (esPantallaDeCuenta(codigo)) {
    return (
      <main className="pagina-cuenta">
        <aside className="lado-marca" aria-label="GASTRO-SIM">
          <p className="nombre-marca">GASTRO-SIM</p>
          <p className="lema">Entrena tu criterio frente a la IA</p>
          <div className="ilustracion" aria-hidden="true">
            <span className="ilustracion-mira" />
          </div>
          <p className="descargo">
            Simulador académico de endoscopia digestiva alta.
            <br />
            No es una herramienta de diagnóstico.
          </p>
        </aside>
        <div className="lado-formulario">
          <section className={ancho ? 'tarjeta ancha' : 'tarjeta'} aria-labelledby="titulo">
            <header className="marca">
              <span className="logo" aria-hidden="true">GS</span>
              <span>GASTRO-SIM</span>
              <small className="codigo">{codigo}</small>
            </header>
            <h1 id="titulo">{titulo}</h1>
            {subtitulo && <p className="subtitulo">{subtitulo}</p>}
            {children}
          </section>
          <p className="pie">Uso exclusivamente académico · No es un dispositivo médico</p>
        </div>
      </main>
    )
  }

  // La demo 3D de desarrollo se monta fuera del enrutador: sin barra (usa rutas).
  const demo = codigo.includes('DEMO')
  return (
    <div className="app">
      {!demo && <BarraSuperior />}
      <main className="contenido">
        <header className="encabezado-pagina">
          <div>
            <h1 id="titulo">{titulo}</h1>
            {subtitulo && <p className="subtitulo">{subtitulo}</p>}
          </div>
          <small className="codigo">{codigo}</small>
        </header>
        <section className={ancho ? 'tarjeta-app' : 'tarjeta-app angosta'} aria-labelledby="titulo">
          {children}
        </section>
        <p className="pie">Uso exclusivamente académico · No es un dispositivo médico</p>
      </main>
    </div>
  )
}

export function Mensaje({ tipo, children }: { tipo: 'error' | 'info'; children: ReactNode }) {
  return (
    <p className={`mensaje ${tipo}`} role={tipo === 'error' ? 'alert' : 'status'}>
      {children}
    </p>
  )
}
