# -*- coding: utf-8 -*-
"""
Created on Wed Jul 15 08:55:37 2026

@author: Alejandro MA
"""
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path
from io import BytesIO


# =========================================================
# CONFIGURACIÓN GENERAL
# =========================================================
st.set_page_config(
    page_title="Sistema de gráficas CMC",
    page_icon="📊",
    layout="wide"
)


# =========================================================
# RUTAS DEL PROYECTO
# =========================================================
RUTA_PROYECTO = Path(__file__).parent
RUTA_LOGO = RUTA_PROYECTO / "logo_cmc.PNG"
RUTA_PLANTILLA = RUTA_PROYECTO / "plantilla_DR1y2.xlsx"


# =========================================================
# ENCABEZADO
# =========================================================
if RUTA_LOGO.exists():
    st.image(
        str(RUTA_LOGO),
        width=220
    )
else:
    st.warning(
        "No se encontró el archivo logo_cmc.png."
    )

st.title(
    "Sistema de generación automática de gráficas"
)

st.subheader(
    "Información Geotécnica"
)

st.write(
    "Descarga la plantilla, completa los datos de monitoreo "
    "y vuelve a subirla para generar las gráficas correspondientes"
)


# =========================================================
# 1. DESCARGAR PLANTILLA
# =========================================================
st.markdown("---")

st.subheader(
    "1. Descargar formato Excel (Depósito de Relaves N°1 y 2)"
)

if RUTA_PLANTILLA.exists():

    with open(RUTA_PLANTILLA, "rb") as archivo:

        contenido_plantilla = archivo.read()

    st.download_button(
        label="📥 Descargar plantilla Excel",
        data=contenido_plantilla,
        file_name="plantilla_DR1y2.xlsx",
        mime=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        )
    )

else:

    st.error(
        "No se encontró el archivo plantilla_DR1y2.xlsx "
        "en la carpeta del proyecto."
    )


# =========================================================
# 2. IMPORTAR ARCHIVO EXCEL
# =========================================================
st.markdown("---")

st.subheader(
    "2. Importar Excel completado"
)

archivo_subido = st.file_uploader(
    "Selecciona el archivo Excel con los datos de los piezómetros",
    type=["xlsx"]
)


# =========================================================
# PROCESAMIENTO DEL ARCHIVO
# =========================================================
if archivo_subido is not None:

    try:

        # La plantilla tiene:
        # Fila 1: Mes / PIEZÓMETROS
        # Fila 2: nombres de los piezómetros
        datos = pd.read_excel(
            archivo_subido,
            sheet_name="Hoja1",
            header=1
        )

        # La primera columna corresponde al mes
        datos = datos.rename(
            columns={
                datos.columns[0]: "Mes"
            }
        )

        # Eliminar columnas completamente vacías
        datos = datos.dropna(
            axis=1,
            how="all"
        )

        # Eliminar filas completamente vacías
        datos = datos.dropna(
            how="all"
        )

        # Eliminar filas sin mes
        datos = datos.dropna(
            subset=["Mes"]
        )

        # Limpiar el texto de la columna Mes
        datos["Mes"] = (
            datos["Mes"]
            .astype(str)
            .str.strip()
        )

        # Identificar columnas de piezómetros
        columnas_piezometros = [
            columna
            for columna in datos.columns
            if columna != "Mes"
        ]

        # Convertir mediciones a valores numéricos
        for columna in columnas_piezometros:

            datos[columna] = pd.to_numeric(
                datos[columna],
                errors="coerce"
            )

        st.success(
            "El archivo se cargó correctamente."
        )


        # =================================================
        # VISTA PREVIA
        # =================================================
        st.subheader(
            "Vista previa de los datos"
        )

        st.dataframe(
            datos,
            use_container_width=True,
            hide_index=True
        )


        # =================================================
        # 3. SELECCIÓN DE PIEZÓMETROS
        # =================================================
        st.markdown("---")

        st.subheader(
            "3. Seleccionar piezómetros"
        )

        # Mostrar solo piezómetros que tengan datos
        piezometros_con_datos = [
            columna
            for columna in columnas_piezometros
            if datos[columna].notna().any()
        ]

        if not piezometros_con_datos:

            st.warning(
                "El archivo no contiene mediciones registradas "
                "para los piezómetros."
            )

        else:

            piezometros_seleccionados = st.multiselect(
                "Selecciona uno o varios piezómetros",
                options=piezometros_con_datos,
                default=piezometros_con_datos
            )

            boton_generar = st.button(
                "📊 Generar gráficas",
                type="primary"
            )


            # =============================================
            # 4. GENERACIÓN DE GRÁFICAS
            # =============================================
            if boton_generar:

                if not piezometros_seleccionados:

                    st.warning(
                        "Debes seleccionar al menos un piezómetro."
                    )

                else:

                    st.markdown("---")

                    st.subheader(
                        "4. Gráficas generadas"
                    )

                    for piezometro in piezometros_seleccionados:

                        datos_grafica = datos[
                            ["Mes", piezometro]
                        ].dropna()

                        if datos_grafica.empty:
                            continue


                        # ---------------------------------
                        # CREAR FIGURA
                        # ---------------------------------
                        fig, ax = plt.subplots(
                            figsize=(9, 5)
                        )

                        ax.plot(
                            datos_grafica["Mes"],
                            datos_grafica[piezometro],
                            marker="o",
                            linewidth=2,
                            markersize=7,
                            color="#0759A6"
                        )


                        # ---------------------------------
                        # VALORES ENCIMA DE LOS PUNTOS
                        # ---------------------------------
                        for mes, valor in zip(
                            datos_grafica["Mes"],
                            datos_grafica[piezometro]
                        ):

                            ax.annotate(
                                f"{valor:.3f}",
                                xy=(mes, valor),
                                xytext=(0, 9),
                                textcoords="offset points",
                                ha="center",
                                va="bottom",
                                fontsize=10,
                                fontweight="bold",
                                color="#0759A6"
                            )


                        # ---------------------------------
                        # TÍTULO Y EJES
                        # ---------------------------------
                        ax.set_title(
                            piezometro,
                            fontsize=22,
                            fontweight="bold",
                            color="#0759A6",
                            pad=18
                        )

                        ax.set_ylabel(
                            "Nivel de agua (m)",
                            fontsize=11,
                            fontweight="bold"
                        )

                        ax.set_xlabel(
                            "Periodo de monitoreo (meses)",
                            fontsize=11,
                            fontweight="bold"
                        )


                        # ---------------------------------
                        # CUADRÍCULA
                        # ---------------------------------
                        ax.grid(
                            True,
                            linestyle="--",
                            linewidth=0.8,
                            alpha=0.5
                        )


                        # ---------------------------------
                        # BORDES
                        # ---------------------------------
                        for borde in ax.spines.values():

                            borde.set_color("#555555")
                            borde.set_linewidth(0.8)


                        # ---------------------------------
                        # AJUSTE AUTOMÁTICO DEL EJE Y
                        # ---------------------------------
                        valor_maximo = datos_grafica[
                            piezometro
                        ].max()

                        valor_minimo = datos_grafica[
                            piezometro
                        ].min()

                        diferencia = (
                            valor_maximo - valor_minimo
                        )

                        margen = max(
                            diferencia * 0.25,
                            0.15
                        )

                        limite_inferior = max(
                            0,
                            valor_minimo - margen
                        )

                        limite_superior = (
                            valor_maximo + margen
                        )

                        ax.set_ylim(
                            limite_inferior,
                            limite_superior
                        )

                        ax.tick_params(
                            axis="x",
                            labelrotation=0
                        )

                        plt.tight_layout()


                        # ---------------------------------
                        # MOSTRAR GRÁFICA
                        # ---------------------------------
                        st.pyplot(fig)


                        # ---------------------------------
                        # GUARDAR GRÁFICA EN MEMORIA
                        # ---------------------------------
                        imagen_png = BytesIO()

                        fig.savefig(
                            imagen_png,
                            format="png",
                            dpi=300,
                            bbox_inches="tight"
                        )

                        imagen_png.seek(0)


                        # ---------------------------------
                        # DESCARGAR GRÁFICA
                        # ---------------------------------
                        nombre_archivo = (
                            f"Grafica_{piezometro}.png"
                        )

                        st.download_button(
                            label=(
                                f"📥 Descargar gráfica "
                                f"{piezometro}"
                            ),
                            data=imagen_png.getvalue(),
                            file_name=nombre_archivo,
                            mime="image/png",
                            key=f"descargar_{piezometro}"
                        )

                        st.markdown("---")

                        # Liberar memoria
                        plt.close(fig)


    except ValueError as error:

        st.error(
            "No se pudo leer la hoja del Excel. "
            "Verifica que la hoja se llame 'Hoja1'."
        )

        st.code(
            str(error)
        )


    except Exception as error:

        st.error(
            "No se pudo procesar el archivo Excel."
        )

        st.code(
            str(error)
        )
