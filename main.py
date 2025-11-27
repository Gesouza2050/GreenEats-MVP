import requests
from flask import Flask, jsonify, request, render_template

app = Flask(__name__)

# --- SUAS CONFIGURAÇÕES (JÁ PREENCHIDAS CORRETAMENTE) ---
AIRTABLE_TOKEN = "patyOyMzcriYSdXPM.ebb394f6aa2f97219ae485171b6fa3f0ae353003b12e72f8143addd58eb1441e"
BASE_ID = "apphklO2owaFDfL2i"
TABLE_NAME = "tblhGChuteUFOApde"  # Usando o ID da tabela que é mais seguro

# URL oficial do Airtable
AIRTABLE_URL = f"https://api.airtable.com/v0/{BASE_ID}/{TABLE_NAME}"
HEADERS = {
    "Authorization": f"Bearer {AIRTABLE_TOKEN}",
    "Content-Type": "application/json"
}

# --- ROTA 1: Site (Frontend) ---
@app.route('/')
def home():
    return render_template('index.html')

# --- ROTA 2: Listar Produtos (Vem do Airtable) ---
@app.route('/produtos', methods=['GET'])
def listar_produtos():
    try:
        response = requests.get(AIRTABLE_URL, headers=HEADERS)
        dados = response.json().get('records', [])

        lista_produtos = []
        for item in dados:
            campos = item.get('fields', {})
            lista_produtos.append({
                "id": item['id'],
                "titulo": campos.get('Titulo', 'Sem nome'),
                "preco": campos.get('Preco', 0),
                "categoria": campos.get('Categoria', '-')
            })

        return jsonify(lista_produtos)
    except Exception as e:
        print(f"Erro: {e}")
        return jsonify([]), 500

# --- ROTA 3: Cadastrar e Validar (Vai para o Airtable) ---
@app.route('/validar-produto', methods=['POST'])
def validar_produto():
    dados = request.json
    erros = []

    # 1. Validação (Regras do Professor)
    try:
        preco = float(dados.get('preco', 0))
    except:
        preco = 0

    if preco <= 0:
        erros.append("O preço deve ser maior que zero.")

    if len(dados.get('titulo', '')) < 5:
        erros.append("O título deve ter pelo menos 5 caracteres.")

    categorias_validas = ['Fruta', 'Legume', 'Verdura']
    if dados.get('categoria') not in categorias_validas:
        erros.append("Categoria inválida.")

    if erros:
        return jsonify({"valido": False, "erros": erros}), 400

    # 2. Salvar no Airtable
    payload = {
        "fields": {
            "Titulo": dados['titulo'],
            "Preco": preco,
            "Categoria": dados['categoria']
        }
    }

    print("Enviando para o Airtable...") # Mensagem no console para debug
    response = requests.post(AIRTABLE_URL, json=payload, headers=HEADERS)

    if response.status_code == 200 or response.status_code == 201:
        return jsonify({"valido": True, "mensagem": "Salvo no Airtable com sucesso!"})
    else:
        print("Erro Airtable:", response.text)
        return jsonify({"valido": False, "erros": ["Erro ao salvar no Airtable"]}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
