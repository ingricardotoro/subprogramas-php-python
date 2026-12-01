#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SUBPROGRAMA EN PYTHON: Calculadora de factura
==============================================

Este script es invocado desde PHP (index.php). Funciona como un
"subprograma externo":

    1. RECIBE parametros  -> un JSON que PHP envia por la entrada estandar (stdin)
    2. EJECUTA funciones  -> cada calculo esta en su propio subprograma (funcion)
    3. RETORNA resultado  -> imprime un JSON por la salida estandar (stdout)

Formato de entrada (ejemplo):
{
    "cliente": "Juan Perez",
    "items": [
        {"descripcion": "Lapiz", "cantidad": 3, "precio": 5.50},
        {"descripcion": "Cuaderno", "cantidad": 2, "precio": 45.00}
    ],
    "descuento": 10,     # porcentaje
    "impuesto": 15       # porcentaje (ISV)
}

Prueba manual desde la terminal:
    echo '{"cliente":"Ana","items":[{"descripcion":"A","cantidad":2,"precio":10}],"descuento":0,"impuesto":15}' | python3 calculadora_factura.py
"""

import sys
import json


# ---------------------------------------------------------------
# SUBPROGRAMA 1: funcion con parametros por valor y valor de retorno
# ---------------------------------------------------------------
def calcular_importe_linea(cantidad, precio):
    """Retorna el importe de una linea: cantidad x precio."""
    return round(cantidad * precio, 2)


# ---------------------------------------------------------------
# SUBPROGRAMA 2: funcion que recibe una coleccion y llama a otro subprograma
# ---------------------------------------------------------------
def calcular_subtotal(items):
    """Recorre los items, calcula el importe de cada uno y retorna
    la lista de lineas procesadas junto con el subtotal."""
    lineas = []
    subtotal = 0.0
    for item in items:
        importe = calcular_importe_linea(item["cantidad"], item["precio"])  # llamada anidada
        lineas.append({**item, "importe": importe})
        subtotal += importe
    return lineas, round(subtotal, 2)   # retorno multiple (tupla)


# ---------------------------------------------------------------
# SUBPROGRAMA 3 y 4: funciones con parametro por defecto
# ---------------------------------------------------------------
def calcular_descuento(monto, porcentaje=0):
    """Retorna el valor del descuento aplicado a un monto."""
    return round(monto * porcentaje / 100, 2)


def calcular_impuesto(base, porcentaje=15):
    """Retorna el impuesto sobre la base imponible (ISV 15% por defecto)."""
    return round(base * porcentaje / 100, 2)


# ---------------------------------------------------------------
# SUBPROGRAMA 5: validacion (procedimiento que lanza error si algo falla)
# ---------------------------------------------------------------
def validar_datos(datos):
    """No retorna valor util: si encuentra un error, lanza una excepcion."""
    if not datos.get("items"):
        raise ValueError("La factura debe tener al menos un producto.")
    for i, item in enumerate(datos["items"], start=1):
        if item["cantidad"] <= 0:
            raise ValueError(f"La cantidad del producto {i} debe ser mayor que cero.")
        if item["precio"] < 0:
            raise ValueError(f"El precio del producto {i} no puede ser negativo.")
    if not 0 <= datos.get("descuento", 0) <= 100:
        raise ValueError("El descuento debe estar entre 0 y 100.")


# ---------------------------------------------------------------
# SUBPROGRAMA PRINCIPAL: orquesta a todos los demas
# ---------------------------------------------------------------
def calcular_factura(datos):
    validar_datos(datos)

    lineas, subtotal = calcular_subtotal(datos["items"])
    descuento = calcular_descuento(subtotal, datos.get("descuento", 0))
    base_imponible = round(subtotal - descuento, 2)
    impuesto = calcular_impuesto(base_imponible, datos.get("impuesto", 15))
    total = round(base_imponible + impuesto, 2)

    return {
        "ok": True,
        "cliente": datos.get("cliente", "Consumidor final"),
        "lineas": lineas,
        "subtotal": subtotal,
        "porcentaje_descuento": datos.get("descuento", 0),
        "descuento": descuento,
        "base_imponible": base_imponible,
        "porcentaje_impuesto": datos.get("impuesto", 15),
        "impuesto": impuesto,
        "total": total,
    }


# ---------------------------------------------------------------
# PUNTO DE ENTRADA: comunicacion con PHP
# ---------------------------------------------------------------
if __name__ == "__main__":
    try:
        entrada = sys.stdin.read()          # 1. recibir parametros
        datos = json.loads(entrada)
        resultado = calcular_factura(datos) # 2. ejecutar
    except Exception as e:
        resultado = {"ok": False, "error": str(e)}

    print(json.dumps(resultado, ensure_ascii=False))  # 3. retornar a PHP
