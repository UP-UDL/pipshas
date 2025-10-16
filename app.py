import streamlit as st
import pandas as pd
import math
import os

# Configuración
REBANADAS_POR_PIZZA = 8
PRECIO_ESPECIAL = 250
PRECIO_BASICA = 199
DESCUENTO_POR_PAR = 15

st.title("Calculadora de Pizzas por Especialidad")

archivo_path = os.path.join(os.path.dirname(__file__), "pipshas.xlsx")
if os.path.exists(archivo_path):
    df = pd.read_excel(archivo_path, header=None)
    especialidades = df.iloc[0, 1:].tolist()
    categorias = df.iloc[1, 1:].tolist()
    costos = df.iloc[2, 1:].tolist()
    personas = df.iloc[3:, 0].tolist()
    rebanadas = df.iloc[3:, 1:].fillna(0).astype(int)

    # Estado para edición dinámica
    if "personas" not in st.session_state:
        st.session_state.personas = personas
        st.session_state.rebanadas = rebanadas.values.tolist()
    if "especialidades" not in st.session_state:
        st.session_state.especialidades = especialidades
        st.session_state.categorias = categorias

    col1, col2 = st.columns([3, 9])

    with col1:
        st.header("Participantes")
        # Agregar participante
        if st.button("Agregar participante"):
            st.session_state.personas.append(f"Participante {len(st.session_state.personas)+1}")
            st.session_state.rebanadas.append([0]*len(st.session_state.especialidades))

        # Borrar participante
        participante_borrar = st.selectbox("Selecciona participante a borrar", st.session_state.personas)
        if st.button("Borrar participante"):
            idx = st.session_state.personas.index(participante_borrar)
            st.session_state.personas.pop(idx)
            st.session_state.rebanadas.pop(idx)

        st.header("Pizzas/Especialidades")
        # Agregar pizza/especialidad
        with st.expander("Agregar nueva pizza/especialidad"):
            nueva_pizza = st.text_input("Nombre de la nueva pizza/especialidad")
            nueva_categoria = st.selectbox("Categoría", ["Especial", "Básica"])
            if st.button("Agregar pizza/especialidad"):
                if nueva_pizza and nueva_categoria:
                    st.session_state.especialidades.append(nueva_pizza)
                    st.session_state.categorias.append(nueva_categoria)
                    for fila in st.session_state.rebanadas:
                        fila.append(0)

        # Borrar pizza/especialidad
        pizza_borrar = st.selectbox("Selecciona pizza/especialidad a borrar", st.session_state.especialidades)
        if st.button("Borrar pizza/especialidad"):
            idx = st.session_state.especialidades.index(pizza_borrar)
            st.session_state.especialidades.pop(idx)
            st.session_state.categorias.pop(idx)
            for fila in st.session_state.rebanadas:
                fila.pop(idx)

    with col2:
        st.subheader("Rebanadas por persona y especialidad")
        edited_rebanadas = st.data_editor(
            pd.DataFrame(
                st.session_state.rebanadas,
                columns=st.session_state.especialidades,
                index=st.session_state.personas
            )
        )

        # Actualizar rebanadas en session_state
        st.session_state.rebanadas = edited_rebanadas.values.tolist()

        total_rebanadas = edited_rebanadas.sum(axis=0)

        # Calcular pizzas necesarias por especialidad (en mitades)
        mitades_por_especialidad = {}
        for esp in st.session_state.especialidades:
            pizzas = total_rebanadas[esp] / REBANADAS_POR_PIZZA
            mitades_por_especialidad[esp] = math.ceil(pizzas * 2) / 2

        st.subheader("Mitades de pizza por especialidad")
        mitades_df = pd.DataFrame({
            "Especialidad": st.session_state.especialidades,
            "Categoría": st.session_state.categorias,
            "Mitades": [mitades_por_especialidad[esp] for esp in st.session_state.especialidades]
        })
        st.write(mitades_df)

        # Agrupar mitades por categoría
        mitades_por_categoria = {}
        for i, esp in enumerate(st.session_state.especialidades):
            cat = st.session_state.categorias[i]
            if cat not in mitades_por_categoria:
                mitades_por_categoria[cat] = []
            mitades_por_categoria[cat].append(mitades_por_especialidad[esp])

        # Calcular total de pizzas por categoría combinando mitades
        pizzas_por_categoria = {}
        for cat, mitades in mitades_por_categoria.items():
            total_mitades = sum(mitades)
            total_pizzas = math.ceil(total_mitades)
            pizzas_por_categoria[cat] = total_pizzas

        st.subheader("Total de pizzas por categoría (combinando mitades)")
        st.write(pizzas_por_categoria)

        # Calcular costo total
        costo_total = 0
        for cat, cantidad in pizzas_por_categoria.items():
            if cat.lower() == "especial":
                precio_unitario = PRECIO_ESPECIAL
            else:
                precio_unitario = PRECIO_BASICA
            pares = cantidad // 2
            resto = cantidad % 2
            costo = pares * (2 * precio_unitario - DESCUENTO_POR_PAR) + resto * precio_unitario
            costo_total += costo

        st.subheader("Costo total")
        st.write(f"${costo_total}")

        # Selector para dividir el costo total entre el número de personas
        st.subheader("Dividir el costo total")
        num_personas = st.selectbox(
            "Selecciona el número de personas para dividir el total:",
            options=list(range(1, len(st.session_state.personas) + 1)),
            index=len(st.session_state.personas) - 1
        )
        costo_por_persona = costo_total / num_personas
        st.write(f"Costo por persona: ${costo_por_persona:.2f}")

        st.info("Las mitades de especialidad se combinan dentro de la misma categoría para optimizar el pedido.")

else:
    st.info("No se encontró el archivo pipshas.xlsx en el directorio actual.")