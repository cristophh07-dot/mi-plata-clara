"""Lista cerrada de categorías y diccionario de comercios conocidos."""

SIN_CLASIFICAR = "Sin clasificar"

CATEGORIAS = [
    # Entra plata
    "Salario", "Rendimientos", "Reembolsos",
    # Sale plata
    "Domicilios", "Mercado", "Restaurantes", "Snacks y café",
    "Transporte", "Viajes", "Vivienda y servicios", "Suscripciones",
    "Ropa", "Compras varias", "Salud", "Educación", "Entretenimiento", "Impuestos y comisiones",
    # Ni una ni otra
    "Personas", "Transferencia propia",
    SIN_CLASIFICAR,
]

# Van en minúscula y sin tildes. Gana la primera que coincida:
# por eso "didi food" está antes que "didi".
COMERCIOS = [
    ("didi food", "Domicilios"),
    ("uber eats", "Domicilios"),
    ("rappi", "Domicilios"),
    ("d1", "Mercado"),
    ("exito", "Mercado"),
    ("ara", "Mercado"),
    ("carulla", "Mercado"),
    ("novaventa", "Snacks y café"),
    ("tostao", "Snacks y café"),
    ("juan valdez", "Snacks y café"),
    ("didi", "Transporte"),
    ("uber", "Transporte"),
    ("metro de medellin", "Transporte"),
    ("wingo", "Viajes"),
    ("avianca", "Viajes"),
    ("latam", "Viajes"),
    ("arriendo", "Vivienda y servicios"),
    ("epm", "Vivienda y servicios"),
    ("netflix", "Suscripciones"),
    ("spotify", "Suscripciones"),
    ("mattelsa", "Ropa"),
    ("cruz verde", "Salud"),
    ("nomina", "Salario"),
    ("reembolso realizado", "Reembolsos"),
    ("rendimiento total", "Rendimientos"),
    ("impuesto del 4x1000", "Impuestos y comisiones"),
    ("costos por retiro", "Impuestos y comisiones"),
]
