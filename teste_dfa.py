# testar_dfa.py
from collections import defaultdict
import csv

# -----------------------------
# Função para ler DFA do CSV
# -----------------------------
def carregar_dfa_csv(arquivo):
    dfa_transitions = {}
    dfa_accepts = {}
    alphabet = []

    with open(arquivo, "r") as f:
        reader = csv.reader(f)
        headers = next(reader)
        alphabet = headers[1:-1]  # colunas do alfabeto

        for row in reader:
            state = row[0].lstrip("*")
            dfa_transitions[state] = {}
            for i, sym in enumerate(alphabet):
                dfa_transitions[state][sym] = row[i + 1]
            if row[-1]:  # estado final
                dfa_accepts[state] = row[-1]

    return dfa_transitions, dfa_accepts, alphabet

# -----------------------------
# Função para testar DFA
# -----------------------------
def testar_dfa(transitions, accepts, input_str, alphabet):
    i = 0
    resultados = []

    while i < len(input_str):
        # Ignorar espaços e separadores
        if input_str[i].isspace():
            i += 1
            continue

        estado = "0"
        j = i
        ultimo_token = None
        ultimo_fim = i

        while j < len(input_str):
            c = input_str[j]
            if c not in alphabet:
                break  # caractere não reconhecido

            estado = transitions.get(estado, {}).get(c, "ERROR")
            if estado == "ERROR":
                break

            # registrar último token final encontrado
            if estado in accepts:
                ultimo_token = accepts[estado]
                ultimo_fim = j + 1
            j += 1

        if ultimo_token:
            resultados.append((input_str[i:ultimo_fim], ultimo_token))
            i = ultimo_fim
        else:
            # caractere isolado não reconhecido
            resultados.append((input_str[i], None))
            i += 1

    return resultados

# -----------------------------
# Execução principal
# -----------------------------
if __name__ == "__main__":
    dfa_transitions, dfa_accepts, alphabet = carregar_dfa_csv("dfa_etapas.csv")

    with open("testes.txt", "r") as f:
        codigo = f.read()

    resultado = testar_dfa(dfa_transitions, dfa_accepts, codigo, alphabet)

    for lex, tok in resultado:
        if tok:
            print(f"{lex}: {tok}")
        else:
            print(f"{lex}: NÃO RECONHECIDO")
