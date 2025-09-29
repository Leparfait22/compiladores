
from collections import defaultdict, deque


# Função para ler AFND do arquivo

def carregar_afnd(arquivo):
    transitions = defaultdict(lambda: defaultdict(set))
    accepts = {}
    with open(arquivo, "r") as f:
        lines = f.readlines()

    i = 0
    # ler transições
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith("Estados finais:"):
            break
        if line.startswith("State"):
            state = int(line.split()[1])
            i += 1
            while i < len(lines) and lines[i].startswith("  "):
                tline = lines[i].strip()
                label, dests = tline.split(" -> ")
                symbol = None if label == "ε" else label
                dest_list = eval(dests)
                transitions[state][symbol].update(dest_list)
                i += 1
        else:
            i += 1

    # ler estados finais
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith("State"):
            parts = line.split(":")
            state = int(parts[0].split()[1])
            token = parts[1].strip()
            accepts[state] = token
        i += 1

    return transitions, accepts


# Funções de execução do AFND

def epsilon_closure(transitions, states):
    stack = list(states)
    closure = set(states)
    while stack:
        s = stack.pop()
        for t in transitions[s].get(None, []):
            if t not in closure:
                closure.add(t)
                stack.append(t)
    return closure

def mover(transitions, states, symbol):
    result = set()
    for s in states:
        result.update(transitions[s].get(symbol, []))
    return result

def testar_afnd(transitions, accepts, input_str):
    i = 0
    resultados = []
    while i < len(input_str):
        estados_atuais = epsilon_closure(transitions, {0})
        j = i
        ultimo_token = None
        ultimo_fim = i

        while j < len(input_str):
            c = input_str[j]
            estados_atuais = epsilon_closure(transitions, mover(transitions, estados_atuais, c))
            if not estados_atuais:
                break
            # verificar se algum estado final foi atingido
            for s in estados_atuais:
                if s in accepts:
                    ultimo_token = accepts[s]
                    ultimo_fim = j + 1
            j += 1

        if ultimo_token:
            resultados.append((input_str[i:ultimo_fim], ultimo_token))
            i = ultimo_fim
        else:
            resultados.append((input_str[i], None))
            i += 1
    return resultados


# Execução principal

if __name__ == "__main__":
    trans, accepts = carregar_afnd("afnd_etapas.txt")

    with open("testes.txt", "r") as f:
        codigo = f.read()

    resultado = testar_afnd(trans, accepts, codigo)

    for lex, tok in resultado:
        if tok:
            print(f"{lex}: {tok}")
        else:
            print(f"{lex}: NÃO RECONHECIDO")