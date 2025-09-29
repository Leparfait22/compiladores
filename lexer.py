# lexer.py
import csv

def load_dfa_from_csv(filename):
    with open(filename, newline="") as csvfile:
        reader = csv.reader(csvfile)
        headers = next(reader)
        alphabet = headers[1:-1]
        dfa = {}
        accepts = {}
        for row in reader:
            state = row[0].strip()
            is_accept = state.startswith("*")
            state = state.lstrip("*")
            trans = {sym: row[i+1] for i, sym in enumerate(alphabet)}
            dfa[state] = trans
            if is_accept and row[-1]:
                accepts[state] = row[-1]
        return dfa, accepts, alphabet

def simulate_dfa(dfa, accepts, alphabet, source_code):
    fita = []
    tabela = []
    current_state = "0"
    lexeme = ""
    line = 1

    def flush_token(error=False):
        nonlocal lexeme, current_state
        if lexeme:
            if current_state in accepts and not error:
                token = accepts[current_state]
            else:
                token = "ERRO"
            fita.append(token)
            tabela.append((line, lexeme, token))
        lexeme = ""
        current_state = "0"

    for ch in source_code:
        if ch == "\n":
            line += 1
            flush_token()  # quebra de linha força flush
            continue

        if ch not in alphabet:
            flush_token()
            continue

        next_state = dfa[current_state].get(ch, "-")
        if next_state == "-" or next_state == "":
            flush_token()
            # tentar processar o caractere atual novamente se ele for válido
            if ch in alphabet:
                lexeme += ch
                current_state = dfa["0"].get(ch, "0")
        else:
            lexeme += ch
            current_state = next_state

    flush_token()  # último lexema
    fita.append("$")
    return fita, tabela

def save_outputs(fita, tabela):
    with open("fita.txt", "w") as f:
        f.write("FITA:\n")
        f.write(" ".join(fita) + "\n")

    with open("tabela.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Linha", "Lexema", "Rótulo"])
        for linha, lex, rotulo in tabela:
            writer.writerow([linha, lex, rotulo])

if __name__ == "__main__":
    dfa, accepts, alphabet = load_dfa_from_csv("dfa_etapas.csv")
    with open("testes.txt") as f:
        source = f.read()

    fita, tabela = simulate_dfa(dfa, accepts, alphabet, source)
    save_outputs(fita, tabela)
    print("✅ Lexer concluído! Gerados: fita.txt e tabela.csv")
