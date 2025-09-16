class FirstFollowCalculator:
    def __init__(self, grammar):
        """
        Inicializa el calculador con una gramática.
        
        Args:
            grammar: Diccionario donde las llaves son no terminales y los valores
                    son listas de producciones (cada producción es una lista de símbolos)
        
        Ejemplo:
            grammar = {
                'E': [['T', 'E_prima']],
                'E_prima': [['+', 'T', 'E_prima'], ['epsilon']],
                'T': [['F', 'T_prima']],
                'T_prima': [['*', 'F', 'T_prima'], ['epsilon']],
                'F': [['(', 'E', ')'], ['id']]
            }
        """
        self.grammar = grammar
        self.non_terminals = set(grammar.keys())
        self.terminals = set()
        self.first_sets = {}
        self.follow_sets = {}
        
        # Extraer terminales de la gramática
        for productions in grammar.values():
            for production in productions:
                for symbol in production:
                    if symbol not in self.non_terminals and symbol != 'epsilon':
                        self.terminals.add(symbol)
        
        # Inicializar conjuntos FIRST y FOLLOW
        for nt in self.non_terminals:
            self.first_sets[nt] = set()
            self.follow_sets[nt] = set()
    
    def calculate_first(self):
        """
        Calcula los conjuntos FIRST para todos los no terminales.
        Implementa el algoritmo del libro de Aho, Sethi y Ullman.
        """
        changed = True
        
        while changed:
            changed = False
            
            for non_terminal in self.non_terminals:
                old_size = len(self.first_sets[non_terminal])
                
                for production in self.grammar[non_terminal]:
                    # Para cada producción A -> X1 X2 ... Xk
                    for i, symbol in enumerate(production):
                        if symbol == 'epsilon':
                            # Si la producción es A -> epsilon
                            self.first_sets[non_terminal].add('epsilon')
                            break
                        
                        elif symbol in self.terminals:
                            # Si Xi es terminal
                            self.first_sets[non_terminal].add(symbol)
                            break
                        
                        elif symbol in self.non_terminals:
                            # Si Xi es no terminal
                            # Agregar FIRST(Xi) - {epsilon} a FIRST(A)
                            first_xi = self.first_sets[symbol].copy()
                            first_xi.discard('epsilon')
                            self.first_sets[non_terminal].update(first_xi)
                            
                            # Si epsilon no está en FIRST(Xi), parar
                            if 'epsilon' not in self.first_sets[symbol]:
                                break
                            
                            # Si llegamos al final y todos los Xi tienen epsilon
                            if i == len(production) - 1:
                                self.first_sets[non_terminal].add('epsilon')
                
                if len(self.first_sets[non_terminal]) > old_size:
                    changed = True
    
    def calculate_follow(self, start_symbol=None):
        """
        Calcula los conjuntos FOLLOW para todos los no terminales.
        
        Args:
            start_symbol: Símbolo inicial de la gramática (opcional)
        """
        # Si no se especifica símbolo inicial, usar el primer no terminal
        if start_symbol is None:
            start_symbol = list(self.non_terminals)[0]
        
        # Agregar $ al conjunto FOLLOW del símbolo inicial
        self.follow_sets[start_symbol].add('$')
        
        changed = True
        
        while changed:
            changed = False
            
            for non_terminal in self.non_terminals:
                for production in self.grammar[non_terminal]:
                    # Para cada producción A -> αBβ
                    for i, symbol in enumerate(production):
                        if symbol in self.non_terminals:
                            old_size = len(self.follow_sets[symbol])
                            
                            # Obtener β (resto de la producción después de B)
                            beta = production[i + 1:]
                            
                            if beta:  # Si β no es vacío
                                # Agregar FIRST(β) - {epsilon} a FOLLOW(B)
                                first_beta = self.first_of_string(beta)
                                first_beta_no_epsilon = first_beta.copy()
                                first_beta_no_epsilon.discard('epsilon')
                                self.follow_sets[symbol].update(first_beta_no_epsilon)
                                
                                # Si epsilon está en FIRST(β), agregar FOLLOW(A) a FOLLOW(B)
                                if 'epsilon' in first_beta:
                                    self.follow_sets[symbol].update(self.follow_sets[non_terminal])
                            else:
                                # Si β es vacío, agregar FOLLOW(A) a FOLLOW(B)
                                self.follow_sets[symbol].update(self.follow_sets[non_terminal])
                            
                            if len(self.follow_sets[symbol]) > old_size:
                                changed = True
    
    def first_of_string(self, string):
        """
        Calcula FIRST de una cadena de símbolos.
        
        Args:
            string: Lista de símbolos
            
        Returns:
            set: Conjunto FIRST de la cadena
        """
        if not string:
            return {'epsilon'}
        
        result = set()
        
        for i, symbol in enumerate(string):
            if symbol == 'epsilon':
                result.add('epsilon')
                break
            
            elif symbol in self.terminals:
                result.add(symbol)
                break
            
            elif symbol in self.non_terminals:
                # Agregar FIRST(symbol) - {epsilon}
                first_symbol = self.first_sets[symbol].copy()
                first_symbol.discard('epsilon')
                result.update(first_symbol)
                
                # Si epsilon no está en FIRST(symbol), parar
                if 'epsilon' not in self.first_sets[symbol]:
                    break
                
                # Si llegamos al final y todos tienen epsilon
                if i == len(string) - 1:
                    result.add('epsilon')
        
        return result
    
    def calculate_first_follow(self, start_symbol=None):
        """
        Calcula tanto FIRST como FOLLOW para la gramática.
        
        Args:
            start_symbol: Símbolo inicial de la gramática
        """
        self.calculate_first()
        self.calculate_follow(start_symbol)
    
    def print_results(self):
        """Imprime los conjuntos FIRST y FOLLOW de manera organizada."""
        print("=== CONJUNTOS FIRST ===")
        for nt in sorted(self.non_terminals):
            first_list = sorted(list(self.first_sets[nt]))
            print(f"FIRST({nt}) = {{{', '.join(first_list)}}}")
        
        print("\n=== CONJUNTOS FOLLOW ===")
        for nt in sorted(self.non_terminals):
            follow_list = sorted(list(self.follow_sets[nt]))
            print(f"FOLLOW({nt}) = {{{', '.join(follow_list)}}}")
    
    def print_grammar(self):
        """Imprime la gramática de manera organizada."""
        print("=== GRAMÁTICA ===")
        for nt in self.non_terminals:
            productions = []
            for production in self.grammar[nt]:
                prod_str = ' '.join(production)
                productions.append(prod_str)
            print(f"{nt} -> {' | '.join(productions)}")
        print()


# Ejemplo de uso
if __name__ == "__main__":
    
    grammar = {
    "S'": [["E"]],          # 0. S' → E
    "E": [["E", "+", "T"],  # 1. E → E + T
          ["T"]],           # 2. E → T
    "T": [["T", "*", "F"],  # 3. T → T * F
          ["F"]],           # 4. T → F
    "F": [["num"],          # 5. F → num
          ["(", "E", ")"]]  # 6. F → ( E )
    }

    calculator1 = FirstFollowCalculator(grammar)
    calculator1.print_grammar()
    calculator1.calculate_first_follow('E')
    calculator1.print_results()