from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from typing import List
from models import EstudianteCreate, EstudianteUpdate, EstudianteResponse
from database import get_db_connection

app = FastAPI(
    title="API de Gestión de Estudiantes",
    description="CRUD completo para gestionar estudiantes",
    version="1.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"mensaje": "API de Estudiantes funcionando!"}

@app.get("/estudiantes/", response_model=List[EstudianteResponse])
async def obtener_estudiantes():
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM estudiantes ORDER BY id")
        return [dict(row) for row in cursor.fetchall()]

@app.get("/estudiantes/{estudiante_id}", response_model=EstudianteResponse)
async def obtener_estudiante(estudiante_id: int):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM estudiantes WHERE id = ?", (estudiante_id,))
        estudiante = cursor.fetchone()
        if not estudiante:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Estudiante con ID {estudiante_id} no encontrado"
            )
        return dict(estudiante)

@app.post("/estudiantes/", response_model=EstudianteResponse, status_code=status.HTTP_201_CREATED)
async def crear_estudiante(estudiante: EstudianteCreate):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        query = """
        INSERT INTO estudiantes (nombre, edad, carrera, promedio)
        VALUES (?, ?, ?, ?)
        RETURNING *
        """
        cursor.execute(query, (
            estudiante.nombre,
            estudiante.edad,
            estudiante.carrera,
            estudiante.promedio
        ))
        nuevo_estudiante = cursor.fetchone()
        if not nuevo_estudiante:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error al crear el estudiante"
            )
        return dict(nuevo_estudiante)

@app.put("/estudiantes/{estudiante_id}", response_model=EstudianteResponse)
async def actualizar_estudiante(estudiante_id: int, estudiante: EstudianteUpdate):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Verificar que existe
        cursor.execute("SELECT * FROM estudiantes WHERE id = ?", (estudiante_id,))
        if not cursor.fetchone():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Estudiante con ID {estudiante_id} no encontrado"
            )
        
        # Construir query dinámica
        campos_actualizar = []
        valores = []
        
        if estudiante.nombre is not None:
            campos_actualizar.append("nombre = ?")
            valores.append(estudiante.nombre)
        if estudiante.edad is not None:
            campos_actualizar.append("edad = ?")
            valores.append(estudiante.edad)
        if estudiante.carrera is not None:
            campos_actualizar.append("carrera = ?")
            valores.append(estudiante.carrera)
        if estudiante.promedio is not None:
            campos_actualizar.append("promedio = ?")
            valores.append(estudiante.promedio)
        
        if not campos_actualizar:
            cursor.execute("SELECT * FROM estudiantes WHERE id = ?", (estudiante_id,))
            return dict(cursor.fetchone())
        
        valores.append(estudiante_id)
        query = f"""
        UPDATE estudiantes
        SET {', '.join(campos_actualizar)}
        WHERE id = ?
        RETURNING *
        """
        cursor.execute(query, valores)
        return dict(cursor.fetchone())

@app.delete("/estudiantes/{estudiante_id}", status_code=status.HTTP_204_NO_CONTENT)
async def eliminar_estudiante(estudiante_id: int):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Verificar que existe
        cursor.execute("SELECT * FROM estudiantes WHERE id = ?", (estudiante_id,))
        if not cursor.fetchone():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Estudiante con ID {estudiante_id} no encontrado"
            )
        
        cursor.execute("DELETE FROM estudiantes WHERE id = ?", (estudiante_id,))
        return None