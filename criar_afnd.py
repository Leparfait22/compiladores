from collections import defaultdict
import string

class NFA:
    def __init__(self):
        self.start = 0
        self.next_state = 1
        self.transitions = defaultdict(lambda: defaultdict(set))
        self.accepts = {}

    def new_state(self):
        s = self.next_state
        self.next_state += 1
        return s

    def add_transition(self, s, symbol, t):
        self.transitions[s][symbol].add(t)

    def add_accept(self, s, token):
        self.accepts[s] = token

# AFND para tokens literais
def nfa_from_literal(literal, token):
    n = NFA()
    cur = n.start
    for ch in literal:
        nxt = n.new_state()
        n.add_transition(cur, ch, nxt)
        cur = nxt
    n.add_accept(cur, token) 
    return n

# AFND para identificador: [a-zA-Z][a-zA-Z0-9]*
def nfa_for_id(token="id"):
    n = NFA()
    start = n.start
    first = n.new_state()
    # primeira letra
    for c in string.ascii_letters:
        n.add_transition(start, c, first)
    # loop de letras/dígitos
    loop = first
    for c in string.ascii_letters + string.digits:
        n.add_transition(loop, c, loop)
    n.add_accept(loop, token)  # estado final correto
    return n

# AFND para números: [0-9]+
def nfa_for_number(token="num"):
    n = NFA()
    start = n.start
    first = n.new_state()
    for c in string.digits:
        n.add_transition(start, c, first)
        n.add_transition(first, c, first)
    n.add_accept(first, token)  # apenas 1 estado final
    return n

# Combina múltiplos NFAs
def combine_nfas(nfa_list):
    base = NFA()
    for nfa in nfa_list:
        offset = base.next_state
        # copiar transições
        for s, trans in nfa.transitions.items():
            for sym, dests in trans.items():
                for d in dests:
                    base.add_transition(s + offset, sym, d + offset)
        # copiar estados finais
        for s, tok in nfa.accepts.items():
            base.add_accept(s + offset, tok)
        # conectar ao início
        base.add_transition(base.start, None, nfa.start + offset)
        base.next_state = offset + nfa.next_state
    return base



# Execução principal
if __name__ == "__main__":
    # Ler tokens de arquivo
    with open("tokens.txt") as f:
        tokens = [line.strip() for line in f if line.strip()]

    nfas = [nfa_from_literal(tok, tok) for tok in tokens if tok not in ["id", "num"]]
    nfas.append(nfa_for_id())       # identificadores
    nfas.append(nfa_for_number())   # números

    afnd_global = combine_nfas(nfas)

    # Salvar AFND em arquivo
    with open("afnd_etapas.txt", "w") as f:
        f.write("AFND transitions:\n")
        for s, trans in afnd_global.transitions.items():
            f.write(f"State {s}\n")
            for sym, dests in trans.items():
                label = "ε" if sym is None else sym
                f.write(f"  {label} -> {list(dests)}\n")
        f.write("\nEstados finais:\n")
        for s, tok in afnd_global.accepts.items():
            f.write(f"  State {s}: {tok}\n")

    print("✅ AFND salvo em afnd_etapas.txt")
