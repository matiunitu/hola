from flask import Flask, render_template, request

app = Flask(__name__)


# =========================================================
# MAPEO HEXADECIMAL MANUAL
# =========================================================

DIGITOS = {
    0: "0",
    1: "1",
    2: "2",
    3: "3",
    4: "4",
    5: "5",
    6: "6",
    7: "7",
    8: "8",
    9: "9",
    10: "A",
    11: "B",
    12: "C",
    13: "D",
    14: "E",
    15: "F"
}

VALORES = {
    "0": 0,
    "1": 1,
    "2": 2,
    "3": 3,
    "4": 4,
    "5": 5,
    "6": 6,
    "7": 7,
    "8": 8,
    "9": 9,
    "A": 10,
    "B": 11,
    "C": 12,
    "D": 13,
    "E": 14,
    "F": 15
}


# =========================================================
# CUALQUIER BASE -> DECIMAL
# Multiplicación posicional
# =========================================================

def a_decimal(numero, base):

    numero = numero.upper()
    resultado = 0

    for caracter in numero:

        if caracter not in VALORES:
            raise ValueError("El número contiene un carácter inválido.")

        valor = VALORES[caracter]

        if valor >= base:
            raise ValueError(
                f"El dígito {caracter} no pertenece a la base {base}."
            )

        # Teorema fundamental de la numeración:
        # resultado = resultado * base + valor
        resultado = resultado * base + valor

    return resultado


# =========================================================
# DECIMAL -> CUALQUIER BASE
# División sucesiva
# =========================================================

def desde_decimal(numero, base):

    if numero == 0:
        return "0"

    residuos = []

    while numero > 0:

        residuo = numero % base
        residuos.append(DIGITOS[residuo])

        numero = numero // base

    resultado = ""

    # Los residuos deben leerse de atrás hacia adelante
    for i in range(len(residuos) - 1, -1, -1):
        resultado += residuos[i]

    return resultado


# =========================================================
# PADDING
# =========================================================

def rellenar_binario(binario, bits):

    while len(binario) < bits:
        binario = "0" + binario

    return binario


# =========================================================
# VALIDACIÓN DE ARQUITECTURA
# =========================================================

def validar_tamano(numero, bits):

    maximo = (2 ** bits) - 1

    if numero < 0:
        raise ValueError("No se permiten números negativos.")

    if numero > maximo:
        raise OverflowError(
            f"Overflow / Desbordamiento de Registro. "
            f"El máximo permitido para {bits} bits es {maximo}."
        )


# =========================================================
# ALU - AND
# =========================================================

def AND(a, b):

    if len(a) != len(b):
        raise ValueError("Los números binarios deben tener la misma longitud.")

    resultado = ""

    for i in range(len(a)):

        if a[i] == "1" and b[i] == "1":
            resultado += "1"
        else:
            resultado += "0"

    return resultado


# =========================================================
# ALU - OR
# =========================================================

def OR(a, b):

    if len(a) != len(b):
        raise ValueError("Los números binarios deben tener la misma longitud.")

    resultado = ""

    for i in range(len(a)):

        if a[i] == "1" or b[i] == "1":
            resultado += "1"
        else:
            resultado += "0"

    return resultado


# =========================================================
# ALU - XOR
# =========================================================

def XOR(a, b):

    if len(a) != len(b):
        raise ValueError("Los números binarios deben tener la misma longitud.")

    resultado = ""

    for i in range(len(a)):

        if a[i] != b[i]:
            resultado += "1"
        else:
            resultado += "0"

    return resultado


# =========================================================
# PÁGINA PRINCIPAL
# =========================================================

@app.route("/", methods=["GET", "POST"])
def inicio():

    resultados = None
    error = None

    alu_resultado = None
    alu_error = None

    if request.method == "POST":

        numero = request.form.get("numero", "").strip()
        base = int(request.form.get("base"))
        bits = int(request.form.get("bits"))

        try:

            # ---------------------------------------------
            # CONVERSIÓN A DECIMAL
            # ---------------------------------------------

            decimal = a_decimal(numero, base)

            # ---------------------------------------------
            # VALIDAR ARQUITECTURA
            # ---------------------------------------------

            validar_tamano(decimal, bits)

            # ---------------------------------------------
            # CONVERSIONES
            # ---------------------------------------------

            binario = desde_decimal(decimal, 2)
            octal = desde_decimal(decimal, 8)
            hexadecimal = desde_decimal(decimal, 16)

            # ---------------------------------------------
            # PADDING
            # ---------------------------------------------

            binario = rellenar_binario(binario, bits)

            resultados = {
                "binario": binario,
                "octal": octal,
                "decimal": decimal,
                "hexadecimal": hexadecimal
            }

        except Exception as e:

            error = str(e)

        # =================================================
        # ALU
        # =================================================

        alu_a = request.form.get("alu_a", "").strip()
        alu_b = request.form.get("alu_b", "").strip()
        operacion = request.form.get("operacion", "")

        if alu_a or alu_b:

            try:

                if not alu_a or not alu_b:
                    raise ValueError("Debes ingresar los dos operandos.")

                # Verificar que sean binarios
                for bit in alu_a:
                    if bit != "0" and bit != "1":
                        raise ValueError("El primer operando no es binario.")

                for bit in alu_b:
                    if bit != "0" and bit != "1":
                        raise ValueError("El segundo operando no es binario.")

                if len(alu_a) != len(alu_b):
                    raise ValueError(
                        "Los operandos deben tener la misma cantidad de bits."
                    )

                if operacion == "AND":
                    alu_resultado = AND(alu_a, alu_b)

                elif operacion == "OR":
                    alu_resultado = OR(alu_a, alu_b)

                elif operacion == "XOR":
                    alu_resultado = XOR(alu_a, alu_b)

            except Exception as e:

                alu_error = str(e)

    return render_template(
        "index.html",
        resultados=resultados,
        error=error,
        alu_resultado=alu_resultado,
        alu_error=alu_error
    )


# =========================================================
# EJECUTAR SERVIDOR
# =========================================================

if __name__ == "__main__":
    app.run(debug=True)