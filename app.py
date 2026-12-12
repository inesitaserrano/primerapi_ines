import json
from pathlib import Path

from flask import Flask, jsonify, request

# Creación de la aplicación Flask
app = Flask(__name__)


def _leer_clientes():
    ruta_json = Path(__file__).resolve().parent / "data" / "datos_clientes.json"
    with ruta_json.open(encoding="utf-8") as archivo:
        return json.load(archivo)


def _valores_de_clave(datos, clave):
    if isinstance(datos, dict):
        for clave_actual, valor in datos.items():
            if clave_actual.casefold() == clave.casefold() and not isinstance(
                valor, (dict, list)
            ):
                yield valor
            yield from _valores_de_clave(valor, clave)
    elif isinstance(datos, list):
        for elemento in datos:
            yield from _valores_de_clave(elemento, clave)


@app.route('/', methods=['GET'])
def home():
    return """
    <!doctype html>
    <html lang="es">
      <head>
        <meta charset="utf-8">
        <title>Índice de la API</title>
      </head>
      <body>
        <h1>Índice de endpoints</h1>
        <table>
          <thead>
            <tr>
              <th>Método</th>
              <th>Descripción</th>
              <th>Ruta</th>
              <th>Ejemplo de uso</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>GET</td>
              <td>Muestra el índice de endpoints de la API.</td>
              <td>/</td>
              <td><a href="/">Abrir el índice</a></td>
            </tr>
            <tr>
              <td>GET</td>
              <td>Devuelve todos los clientes o los que coinciden con los filtros.</td>
              <td>/clientes</td>
              <td>
                <a href="/clientes">/clientes</a><br>
                <a href="/clientes?q=nombre:ana+apellido:gómez">/clientes?q=nombre:ana+apellido:gómez</a>
              </td>
            </tr>
            <tr>
              <td>GET</td>
              <td>Devuelve el cliente cuyo ID coincide con el indicado.</td>
              <td>/clientes/&lt;id_cliente&gt;</td>
              <td>
                <a href="/clientes/CLI-2026-894021">/clientes/CLI-2026-894021</a>
              </td>
            </tr>
          </tbody>
        </table>
      </body>
    </html>
    """


# Definición de la ruta (/clientes) con un método GET
@app.route('/clientes', methods=['GET'])
def obtener_clientes():
    clientes = _leer_clientes()
    consulta = request.args.get("q")
    if consulta:
        filtros = []
        for filtro in consulta.split():
            if ":" not in filtro:
                return jsonify({"error": "Formato de filtro inválido"}), 400
            clave, texto = filtro.split(":", 1)
            if not clave or not texto:
                return jsonify({"error": "Formato de filtro inválido"}), 400
            filtros.append((clave, texto.casefold()))

        clientes = [
            cliente
            for cliente in clientes
            if all(
                any(
                    texto in str(valor).casefold()
                    for valor in _valores_de_clave(cliente, clave)
                )
                for clave, texto in filtros
            )
        ]
    return jsonify(clientes)


@app.route('/clientes/<id_cliente>', methods=['GET'])
def obtener_cliente_id(id_cliente):
    clientes = _leer_clientes()
    cliente = next(
        (cliente for cliente in clientes if cliente["id_cliente"] == id_cliente),
        None
    )
    if cliente is None:
        return jsonify({"error": "Cliente no encontrado"}), 404

    return jsonify(cliente)


if __name__ == '__main__':
    app.run(debug=True, port=5000)