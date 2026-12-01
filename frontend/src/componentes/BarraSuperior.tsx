// Responsable: Cristian Cruz · Barra superior de la aplicación (W06) y menú de usuario (W17).
// Solo navega y cierra sesión: los permisos los sigue verificando la API.
import { Link, NavLink, useLocation, useNavigate } from 'react-router'

import { esDocente } from '../estado/docente'
import { useSesion } from '../estado/sesion'
import { cerrarSesion } from '../servicios/auth'

const ROLES = { estudiante: 'Estudiante', docente: 'Docente', admin: 'Administrador' } as const

export function BarraSuperior() {
  const perfil = useSesion((s) => s.perfil)
  const navegar = useNavigate()
  const { pathname } = useLocation()
  const enSimulador = pathname.startsWith('/caso') || pathname.startsWith('/intento')
  const clase = ({ isActive }: { isActive: boolean }) => (isActive ? 'activo' : undefined)

  async function salir() {
    await cerrarSesion()
    navegar('/ingresar', { replace: true })
  }

  return (
    <header className="barra-superior">
      <Link to="/inicio" className="barra-marca">
        GASTRO-SIM
      </Link>
      <nav className="barra-nav" aria-label="Navegación principal">
        <NavLink to="/inicio" end className={clase}>
          Inicio
        </NavLink>
        <NavLink to="/inicio#nuevo-caso" className={enSimulador ? 'activo' : undefined}>
          Simulador
        </NavLink>
        <NavLink to="/desempeno" className={clase}>
          Mi desempeño
        </NavLink>
        {esDocente(perfil) && (
          <NavLink to="/docente/casos" className={() => (pathname.startsWith('/docente') ? 'activo' : undefined)}>
            Docente
          </NavLink>
        )}
      </nav>
      <span className="insignia-academica">⚠ Uso académico · no diagnóstico</span>
      {perfil && (
        <details className="menu-usuario">
          <summary>
            <span className="avatar" aria-hidden="true">
              {perfil.nombre_visible.slice(0, 1).toUpperCase()}
            </span>
            <span className="menu-nombre">{ROLES[perfil.rol] ?? perfil.rol}</span>
          </summary>
          <div className="menu-panel">
            <p className="menu-quien">
              <strong>{perfil.nombre_visible}</strong>
              <small>{perfil.email}</small>
            </p>
            <p className="menu-dato">Sesión verificada con doble factor ✔</p>
            <Link to="/desempeno">Mi desempeño</Link>
            <button type="button" className="secundario" onClick={salir}>
              Cerrar sesión
            </button>
          </div>
        </details>
      )}
    </header>
  )
}
