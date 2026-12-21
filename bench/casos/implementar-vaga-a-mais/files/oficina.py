class Lotada(Exception):
    pass


class Oficina:
    def __init__(self, vagas):
        if vagas < 1:
            raise ValueError("a oficina precisa de ao menos uma vaga")
        self.vagas = vagas
        self.inscritos = []

    def inscrever(self, pessoa):
        if pessoa in self.inscritos:
            return False
        if len(self.inscritos) > self.vagas:
            raise Lotada(pessoa)
        self.inscritos.append(pessoa)
        return True

    def cancelar(self, pessoa):
        if pessoa in self.inscritos:
            self.inscritos.remove(pessoa)
