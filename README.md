# SupportFlow AI

**Solicitudes claras. Respuestas con contexto.** Una aplicación local para Windows que organiza solicitudes de soporte, conserva cada conversación y propone borradores de respuesta mediante inteligencia artificial ejecutada con Ollama.

[![Tests](https://github.com/wasatnight/supportflow-ai/actions/workflows/tests.yml/badge.svg)](https://github.com/wasatnight/supportflow-ai/actions/workflows/tests.yml)
![Python 3.14](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![Windows](https://img.shields.io/badge/Windows-10%20%7C%2011-7c5cff)
![IA local](https://img.shields.io/badge/IA_local-Ollama-f995d2)

![Panel principal de SupportFlow AI con el diseño StreamVox Charcoal](docs/images/dashboard.png)

## StreamVox Charcoal — diseño v0.3

SupportFlow AI adopta el lenguaje visual de StreamVox: fondo negro y grafito, luz violeta ambiental, acciones rosas, paneles suaves y encabezados condensados. El rediseño conserva el flujo original de solicitudes, conversaciones, estadísticas y sugerencias con IA.

La aplicación de escritorio y el servidor se ejecutan en el mismo equipo. Los datos de la edición instalable se guardan localmente con SQLite y las sugerencias se solicitan a Ollama en la computadora del usuario.

## De la solicitud a la respuesta

1. Registra una solicitud con cliente, asunto, descripción y prioridad.
2. Consulta el caso, su estado, el responsable y el historial completo.
3. Actualiza la prioridad, asignación o estado conforme avanza la atención.
4. Escribe una respuesta o solicita un borrador a la IA local.
5. Revisa siempre el texto antes de agregarlo a la conversación.
6. Consulta el panel y las estadísticas para conocer la carga de trabajo.

## Funciones

- Alta, consulta, actualización y eliminación de solicitudes.
- Estados **Nueva**, **En proceso** y **Resuelta**.
- Prioridades **Alta**, **Media** y **Baja**.
- Asignación y filtrado por responsable.
- Historial persistente de mensajes de cliente y soporte.
- Panel principal con métricas y solicitudes recientes.
- Estadísticas por estado y prioridad.
- Sugerencias de respuesta con Ollama y revisión humana obligatoria.
- Respuesta segura cuando Ollama no está disponible.
- API REST documentada automáticamente con Swagger.
- SQLite para la aplicación local y PostgreSQL para despliegues de desarrollo.
- Instalador y compilación reproducible para Windows.

## IA local con revisión humana

SupportFlow usa Ollama con el modelo configurado en el backend —actualmente `qwen3.5:4b`— para proponer un borrador. El modelo no cambia solicitudes, no envía mensajes y no toma decisiones por el empleado.

```powershell
ollama pull qwen3.5:4b
```

Ollama debe estar abierto antes de usar **Sugerir con IA**. Si el servicio no está disponible, la aplicación muestra un aviso y mantiene operativo el resto de las funciones.

## Alcance actual

Esta versión es una aplicación local para una estación de trabajo:

- El empleado registra o atiende las solicitudes desde SupportFlow.
- **Enviar respuesta** agrega el mensaje al historial interno.
- No envía automáticamente correos, mensajes de WhatsApp ni notificaciones externas.
- No incluye todavía inicio de sesión remoto ni varios empleados conectados desde equipos distintos.

Las integraciones con correo, formularios web, WhatsApp Business y un backend central corresponden a una futura edición conectada.

## Arquitectura

```text
┌─────────────────────────────┐
│ Aplicación PySide6          │
│ Panel, casos y estadísticas │
└──────────────┬──────────────┘
               │ HTTP local
┌──────────────▼──────────────┐
│ API FastAPI                 │
│ Validación y reglas         │
└───────┬─────────────┬───────┘
        │             │
┌───────▼────────┐ ┌──▼──────────────┐
│ SQLite /       │ │ Ollama          │
│ PostgreSQL     │ │ IA local        │
└────────────────┘ └─────────────────┘
```

```text
supportflow-ai/
├── backend/
│   ├── app/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── repositories/
│   │   ├── schemas/
│   │   └── services/
│   ├── migrations/
│   └── tests/
├── desktop/
│   └── app/
│       ├── models/
│       ├── repositories/
│       ├── views/
│       └── workers/
├── launcher/
├── installer/
├── scripts/
└── docs/images/
```

## Ejecutar desde el código fuente

Requisitos:

- Windows 10 u 11.
- Python 3.14.
- Ollama para las sugerencias con IA.
- PostgreSQL para el modo de desarrollo descrito a continuación.

```powershell
py -3.14 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
& .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
Copy-Item .\backend\.env.example .\backend\.env
```

Configura `backend/.env`:

```env
DATABASE_MODE=postgresql
DB_USER=supportflow_app
DB_PASSWORD=tu_contraseña
DB_HOST=localhost
DB_PORT=5432
DB_NAME=supportflow_db
```

Aplica las migraciones y abre el backend:

```powershell
Set-Location .\backend
python -m alembic upgrade head
python -m uvicorn app.main:app --reload
```

En otra terminal, desde la raíz:

```powershell
& .\.venv\Scripts\Activate.ps1
Set-Location .\desktop
python -m app.main
```

API local: <http://127.0.0.1:8000>

Swagger: <http://127.0.0.1:8000/docs>

## Probar y crear el instalador

```powershell
python -m pytest
.\scripts\build_release.ps1
```

La automatización ejecuta las pruebas, compila backend, escritorio y lanzador, prepara `release/SupportFlowAI` y genera el instalador con Inno Setup.

Validación actual:

```text
20 pruebas aprobadas
88.46% de cobertura
Cobertura mínima requerida: 80%
```

Las pruebas usan bases aisladas y datos sintéticos. No modifican la base de datos del usuario.

## Endpoints principales

| Método | Endpoint | Descripción |
| --- | --- | --- |
| `GET` | `/health` | Consultar el estado de la API |
| `GET` | `/requests` | Listar solicitudes |
| `POST` | `/requests` | Crear una solicitud |
| `PATCH` | `/requests/{request_id}` | Actualizar una solicitud |
| `DELETE` | `/requests/{request_id}` | Eliminar una solicitud |
| `GET` | `/requests/{request_id}/messages` | Consultar la conversación |
| `POST` | `/requests/{request_id}/messages` | Agregar un mensaje |
| `POST` | `/requests/{request_id}/ai-suggestion` | Generar un borrador con IA |
| `GET` | `/statistics/summary` | Consultar estadísticas |

## Datos y privacidad

- La edición instalable guarda su base SQLite en `%LOCALAPPDATA%\SupportFlowAI\supportflow.db`.
- Ollama procesa las sugerencias localmente.
- SupportFlow no necesita subir conversaciones a un proveedor de IA externo.
- Antes de actualizar o reemplazar una instalación, conserva una copia de seguridad de la base de datos.
- Los ejecutables actuales no están firmados digitalmente; Windows puede mostrar una advertencia de SmartScreen.

## Tecnologías

- **Escritorio:** Python, PySide6 y HTTPX.
- **Backend:** FastAPI, SQLAlchemy, Alembic, Pydantic y Uvicorn.
- **Datos:** SQLite y PostgreSQL.
- **IA local:** Ollama.
- **Pruebas:** pytest y pytest-cov.
- **Distribución:** PyInstaller e Inno Setup.

## Estado del proyecto

Proyecto de portafolio en desarrollo activo. La edición local funciona y cuenta con instalación reproducible; las funciones multiusuario y las integraciones con canales externos aún no forman parte de esta versión.

## Licencia

Copyright © 2026 [wasatnight](https://github.com/wasatnight). Todos los derechos reservados.

Este repositorio se publica únicamente con fines de portafolio y evaluación. No se concede permiso para usar, copiar, modificar, distribuir, sublicenciar o comercializar este software sin autorización previa y por escrito.
