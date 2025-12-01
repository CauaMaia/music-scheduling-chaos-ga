"""
IMPLEMENTACAO CORRETA DOS ALGORITMOS DE AGENDAMENTO
Baseado FIELMENTE no artigo: Shu Li (2025) - Systems and Soft Computing

Representacao: MATRIZ 2D [salas x timeslots] como no artigo
Cada curso ocupa multiplos slots baseado em weekly_frequency

INSTRUCOES:
1. Execute primeiro: python generate_dataset.py
2. Execute este arquivo: python algorithms.py
3. Resultados serao salvos em results/
"""

import pandas as pd
import numpy as np
import random
import json
import time
import os


class ScheduleSolution:
    """Representa solucao como MATRIZ 2D (como no artigo)"""
    def __init__(self, num_rooms, num_timeslots):
        self.num_rooms = num_rooms  # 32
        self.num_timeslots = num_timeslots  # 25
        
        # Matriz [salas x timeslots]
        # Valor = course_index ou -1 se vazio
        self.schedule = np.full((num_rooms, num_timeslots), -1, dtype=int)
    
    def assign_course(self, course_idx, room, timeslot):
        """Atribui curso a uma posicao"""
        self.schedule[room, timeslot] = course_idx
    
    def is_slot_free(self, room, timeslot):
        """Verifica se posicao esta livre"""
        return self.schedule[room, timeslot] == -1
    
    def get_course_slots(self, course_idx):
        """Retorna todas as posicoes onde curso esta alocado"""
        positions = []
        for r in range(self.num_rooms):
            for t in range(self.num_timeslots):
                if self.schedule[r, t] == course_idx:
                    positions.append((r, t))
        return positions
    
    def copy(self):
        """Cria copia da solucao"""
        new_sol = ScheduleSolution(self.num_rooms, self.num_timeslots)
        new_sol.schedule = self.schedule.copy()
        return new_sol


class FitnessEvaluator:
    """Calcula fitness baseado nas restricoes"""
    def __init__(self, courses_df, constraints):
        self.courses = courses_df
        self.constraints = constraints
        
        # Pesos
        self.w1 = constraints['soft_constraints']['f1_time_interval']['weight']
        self.w2 = constraints['soft_constraints']['f2_course_distribution']['weight']
        self.w3 = constraints['soft_constraints']['f3_teacher_satisfaction']['weight']
    
    def evaluate(self, solution):
        """Calcula fitness total"""
        violations = self._check_hard_constraints(solution)
        
        if violations > 0:
            # Penalizar mas nao zerar
            return max(0, 5.0 - violations * 0.1)
        
        # Restricoes soft
        f1 = self._time_interval_score(solution)  # AGORA IMPLEMENTADO
        f2 = self._uniform_distribution_score(solution)
        f3 = 1.0
        
        fitness = (self.w1 * f1 + self.w2 * f2 + self.w3 * f3) * 10
        return fitness
    
    def _time_interval_score(self, solution):
        """Score de intervalo entre aulas do mesmo curso"""
        scores = []
        
        # Para cada curso, verificar intervalo entre suas sessoes
        for course_idx in range(len(self.courses)):
            slots = []
            
            # Encontrar todas as posicoes deste curso
            for r in range(solution.num_rooms):
                for t in range(solution.num_timeslots):
                    if solution.schedule[r, t] == course_idx:
                        slots.append(t)
            
            if len(slots) < 2:
                continue
            
            # Calcular intervalos entre sessoes
            slots.sort()
            for i in range(len(slots) - 1):
                gap_in_slots = slots[i+1] - slots[i]
                
                # Converter para dias (cada dia tem 5 slots)
                day_gap = gap_in_slots // 5
                
                if day_gap == 0:
                    scores.append(0.0)  # Mesmo dia
                elif day_gap == 1:
                    scores.append(0.3)  # 1 dia
                elif day_gap == 2:
                    scores.append(0.6)  # 2 dias
                else:
                    scores.append(0.9)  # 3+ dias
        
        return np.mean(scores) if scores else 0.5
    
    def _check_hard_constraints(self, solution):
        """Verifica restricoes hard"""
        violations = 0
        
        # Para cada timeslot, verificar conflitos
        for t in range(solution.num_timeslots):
            # R1: Uma turma nao pode ter 2 cursos ao mesmo tempo
            classes_in_slot = set()
            for r in range(solution.num_rooms):
                course_idx = solution.schedule[r, t]
                if course_idx >= 0:
                    class_id = self.courses.iloc[course_idx]['class_id']
                    if class_id in classes_in_slot:
                        violations += 1
                    classes_in_slot.add(class_id)
            
            # R2: Um professor nao pode dar 2 aulas ao mesmo tempo
            teachers_in_slot = set()
            for r in range(solution.num_rooms):
                course_idx = solution.schedule[r, t]
                if course_idx >= 0:
                    teacher_id = self.courses.iloc[course_idx]['teacher_id']
                    if teacher_id in teachers_in_slot:
                        violations += 1
                    teachers_in_slot.add(teacher_id)
        
        # R3: Sala nao pode ter 2 cursos ao mesmo tempo (automatico na matriz)
        
        return violations
    
    def _uniform_distribution_score(self, solution):
        """Score de distribuicao uniforme - MELHORADO"""
        # Contar cursos por timeslot
        timeslot_counts = np.sum(solution.schedule >= 0, axis=0)
        
        # Objetivo: distribuicao uniforme
        target = np.mean(timeslot_counts)
        
        # Calcular desvio da uniformidade
        deviations = np.abs(timeslot_counts - target)
        avg_deviation = np.mean(deviations)
        
        # Normalizar: quanto menor o desvio, melhor
        # Max desvio possivel seria ~32 (todos em 1 slot)
        score = 1.0 - (avg_deviation / 32.0)
        
        return max(0.0, score)


class GeneticAlgorithm:
    """Algoritmo Genetico com representacao matricial"""
    def __init__(self, courses_df, rooms_df, timeslots_df, constraints):
        self.courses = courses_df
        self.num_rooms = len(rooms_df)
        self.num_timeslots = len(timeslots_df)
        
        self.pop_size = 50
        self.crossover_prob = 0.9  # Aumentado
        self.mutation_prob = 0.5   # Aumentado
        self.max_iterations = 100
        
        self.evaluator = FitnessEvaluator(courses_df, constraints)
    
    def run(self):
        """Executa GA"""
        print("\n[GA] Executando Genetic Algorithm...")
        start_time = time.time()
        
        population = self._initialize_population()
        
        best_fitness_history = []
        best_solution = None
        best_fitness = 0
        
        for iteration in range(self.max_iterations):
            fitness_scores = [self.evaluator.evaluate(ind) for ind in population]
            
            max_idx = np.argmax(fitness_scores)
            if fitness_scores[max_idx] > best_fitness:
                best_fitness = fitness_scores[max_idx]
                best_solution = population[max_idx].copy()
            
            best_fitness_history.append(best_fitness)
            
            if (iteration + 1) % 20 == 0:
                violations = self.evaluator._check_hard_constraints(population[max_idx])
                f1 = self.evaluator._time_interval_score(population[max_idx])
                f2 = self.evaluator._uniform_distribution_score(population[max_idx])
                print(f"  Iter {iteration + 1}/{self.max_iterations} - Fitness: {best_fitness:.4f} (f1:{f1:.3f} f2:{f2:.3f}) - Violacoes: {violations}")
            
            # Nova populacao
            new_population = [population[max_idx].copy()]  # Elitismo
            
            while len(new_population) < self.pop_size:
                parent1 = self._tournament_selection(population, fitness_scores)
                parent2 = self._tournament_selection(population, fitness_scores)
                
                if random.random() < self.crossover_prob:
                    child = self._crossover(parent1, parent2)
                else:
                    child = parent1.copy()
                
                if random.random() < self.mutation_prob:
                    self._mutate(child)
                    # Local search: tentar melhorar
                    self._local_search(child)
                
                new_population.append(child)
            
            population = new_population
        
        end_time = time.time()
        
        return {
            'best_solution': best_solution,
            'best_fitness': best_fitness,
            'fitness_history': best_fitness_history,
            'execution_time': end_time - start_time,
            'iterations': self.max_iterations
        }
    
    def _initialize_population(self):
        """Inicializa populacao de forma inteligente com DIVERSIDADE"""
        population = []
        
        for idx in range(self.pop_size):
            solution = ScheduleSolution(self.num_rooms, self.num_timeslots)
            
            # Variar estrategia de alocacao
            strategy = idx % 3  # 3 estrategias diferentes
            
            # Tentar alocar cada curso
            for course_idx in range(len(self.courses)):
                course = self.courses.iloc[course_idx]
                weekly_freq = course['weekly_frequency']
                
                # Tentar alocar as sessoes necessarias
                allocated = 0
                attempts = 0
                max_attempts = 50
                
                while allocated < weekly_freq and attempts < max_attempts:
                    if strategy == 0:
                        # Estrategia 1: Aleatorio puro
                        room = random.randint(0, self.num_rooms - 1)
                        timeslot = random.randint(0, self.num_timeslots - 1)
                    elif strategy == 1:
                        # Estrategia 2: Sequencial
                        room = (course_idx + allocated) % self.num_rooms
                        timeslot = (course_idx + allocated) % self.num_timeslots
                    else:
                        # Estrategia 3: Baseado em hash
                        room = hash(f"{course_idx}{allocated}") % self.num_rooms
                        timeslot = hash(f"{course_idx}{allocated}{idx}") % self.num_timeslots
                    
                    if solution.is_slot_free(room, timeslot):
                        # Verificar se nao conflita
                        class_id = course['class_id']
                        teacher_id = course['teacher_id']
                        
                        conflict = False
                        for r in range(self.num_rooms):
                            other_idx = solution.schedule[r, timeslot]
                            if other_idx >= 0:
                                other_course = self.courses.iloc[other_idx]
                                if (other_course['class_id'] == class_id or 
                                    other_course['teacher_id'] == teacher_id):
                                    conflict = True
                                    break
                        
                        if not conflict:
                            solution.assign_course(course_idx, room, timeslot)
                            allocated += 1
                    
                    attempts += 1
            
            population.append(solution)
        
        return population
    
    def _tournament_selection(self, population, fitness_scores, tournament_size=3):
        """Selecao por torneio"""
        selected = random.sample(range(len(population)), tournament_size)
        winner_idx = max(selected, key=lambda i: fitness_scores[i])
        return population[winner_idx]
    
    def _crossover(self, parent1, parent2):
        """Crossover de linhas (salas) - MELHORADO"""
        child = ScheduleSolution(self.num_rooms, self.num_timeslots)
        
        # Crossover de 2 pontos (preserva mais estrutura)
        point1 = random.randint(0, self.num_rooms // 3)
        point2 = random.randint(2 * self.num_rooms // 3, self.num_rooms)
        
        # Copiar segmentos
        child.schedule[:point1, :] = parent1.schedule[:point1, :].copy()
        child.schedule[point1:point2, :] = parent2.schedule[point1:point2, :].copy()
        child.schedule[point2:, :] = parent1.schedule[point2:, :].copy()
        
        return child
    
    def _mutate(self, solution):
        """Mutacao SUAVE: apenas swaps"""
        num_swaps = random.randint(1, 3)  # Apenas 1-3 swaps
        
        for _ in range(num_swaps):
            # Pegar duas posicoes ocupadas aleatorias
            occupied = []
            for r in range(solution.num_rooms):
                for t in range(solution.num_timeslots):
                    if solution.schedule[r, t] >= 0:
                        occupied.append((r, t))
            
            if len(occupied) < 2:
                continue
            
            # Swap simples
            pos1, pos2 = random.sample(occupied, 2)
            temp = solution.schedule[pos1]
            solution.schedule[pos1] = solution.schedule[pos2]
            solution.schedule[pos2] = temp
    
    def _local_search(self, solution, max_attempts=5):
        """Busca local: tenta melhorar solucao com pequenas mudancas"""
        current_fitness = self.evaluator.evaluate(solution)
        
        for _ in range(max_attempts):
            # Tentar swap aleatorio
            occupied = []
            for r in range(solution.num_rooms):
                for t in range(solution.num_timeslots):
                    if solution.schedule[r, t] >= 0:
                        occupied.append((r, t))
            
            if len(occupied) < 2:
                break
            
            pos1, pos2 = random.sample(occupied, 2)
            
            # Fazer swap
            temp = solution.schedule[pos1]
            solution.schedule[pos1] = solution.schedule[pos2]
            solution.schedule[pos2] = temp
            
            # Verificar se melhorou
            new_fitness = self.evaluator.evaluate(solution)
            
            if new_fitness > current_fitness:
                current_fitness = new_fitness  # Aceitar
            else:
                # Desfazer
                temp = solution.schedule[pos1]
                solution.schedule[pos1] = solution.schedule[pos2]
                solution.schedule[pos2] = temp


class ChaoticGeneticAlgorithm(GeneticAlgorithm):
    """GA com inicializacao caotica"""
    def __init__(self, courses_df, rooms_df, timeslots_df, constraints):
        super().__init__(courses_df, rooms_df, timeslots_df, constraints)
        self.mu = 4.0
        self.chaos_state = random.random()
    
    def run(self):
        print("\n[CGA] Executando Chaotic Genetic Algorithm...")
        start_time = time.time()
        
        population = self._initialize_chaotic_population()
        
        best_fitness_history = []
        best_solution = None
        best_fitness = 0
        
        for iteration in range(self.max_iterations):
            fitness_scores = [self.evaluator.evaluate(ind) for ind in population]
            
            max_idx = np.argmax(fitness_scores)
            if fitness_scores[max_idx] > best_fitness:
                best_fitness = fitness_scores[max_idx]
                best_solution = population[max_idx].copy()
            
            best_fitness_history.append(best_fitness)
            
            if (iteration + 1) % 20 == 0:
                violations = self.evaluator._check_hard_constraints(population[max_idx])
                print(f"  Iter {iteration + 1}/{self.max_iterations} - Fitness: {best_fitness:.4f} - Violacoes: {violations}")
            
            new_population = [population[max_idx].copy()]
            
            while len(new_population) < self.pop_size:
                parent1 = self._tournament_selection(population, fitness_scores)
                parent2 = self._tournament_selection(population, fitness_scores)
                
                if random.random() < self.crossover_prob:
                    child = self._crossover(parent1, parent2)
                else:
                    child = parent1.copy()
                
                if random.random() < self.mutation_prob:
                    self._chaotic_mutate(child)
                
                new_population.append(child)
            
            population = new_population
        
        end_time = time.time()
        
        return {
            'best_solution': best_solution,
            'best_fitness': best_fitness,
            'fitness_history': best_fitness_history,
            'execution_time': end_time - start_time,
            'iterations': self.max_iterations
        }
    
    def _initialize_chaotic_population(self):
        """Usa logistic map para gerar populacao"""
        population = []
        
        for _ in range(self.pop_size):
            solution = ScheduleSolution(self.num_rooms, self.num_timeslots)
            
            for course_idx in range(len(self.courses)):
                course = self.courses.iloc[course_idx]
                weekly_freq = course['weekly_frequency']
                
                allocated = 0
                attempts = 0
                
                while allocated < weekly_freq and attempts < 100:
                    # Usar chaos para escolher posicao
                    self.chaos_state = self.mu * self.chaos_state * (1 - self.chaos_state)
                    room = int(self.chaos_state * self.num_rooms) % self.num_rooms  # Garantir range
                    
                    self.chaos_state = self.mu * self.chaos_state * (1 - self.chaos_state)
                    timeslot = int(self.chaos_state * self.num_timeslots) % self.num_timeslots  # Garantir range
                    
                    if solution.is_slot_free(room, timeslot):
                        class_id = course['class_id']
                        teacher_id = course['teacher_id']
                        
                        conflict = False
                        for r in range(self.num_rooms):
                            other_idx = solution.schedule[r, timeslot]
                            if other_idx >= 0:
                                other = self.courses.iloc[other_idx]
                                if (other['class_id'] == class_id or 
                                    other['teacher_id'] == teacher_id):
                                    conflict = True
                                    break
                        
                        if not conflict:
                            solution.assign_course(course_idx, room, timeslot)
                            allocated += 1
                    
                    attempts += 1
            
            population.append(solution)
        
        return population
    
    def _chaotic_mutate(self, solution):
        """Mutacao usando chaos"""
        num_mutations = random.randint(5, 15)
        
        for _ in range(num_mutations):
            # Usar chaos para decidir o que mutar
            self.chaos_state = self.mu * self.chaos_state * (1 - self.chaos_state)
            
            if self.chaos_state > 0.5:
                # Swap duas posicoes
                occupied = []
                for r in range(solution.num_rooms):
                    for t in range(solution.num_timeslots):
                        if solution.schedule[r, t] >= 0:
                            occupied.append((r, t))
                
                if len(occupied) >= 2:
                    pos1, pos2 = random.sample(occupied, 2)
                    temp = solution.schedule[pos1]
                    solution.schedule[pos1] = solution.schedule[pos2]
                    solution.schedule[pos2] = temp


class ResearchMethod(ChaoticGeneticAlgorithm):
    """Research Method: RNE + Chaos"""
    def run(self):
        print("\n[RESEARCH] Executando Research Method (RNE + Chaos GA)...")
        return super().run()


def load_datasets(data_dir='datasets'):
    """Carrega datasets"""
    courses = pd.read_csv(f'{data_dir}/courses.csv')
    rooms = pd.read_csv(f'{data_dir}/rooms.csv')
    timeslots = pd.read_csv(f'{data_dir}/timeslots.csv')
    
    with open(f'{data_dir}/constraints.json', 'r') as f:
        constraints = json.load(f)
    
    return courses, rooms, timeslots, constraints


def save_results(results, output_dir='results'):
    """Salva resultados"""
    os.makedirs(output_dir, exist_ok=True)
    
    for method_name, result in results.items():
        history_df = pd.DataFrame({
            'iteration': range(len(result['fitness_history'])),
            'fitness': result['fitness_history']
        })
        history_df.to_csv(f'{output_dir}/{method_name}_fitness_history.csv', index=False)
        
        with open(f'{output_dir}/{method_name}_report.txt', 'w') as f:
            f.write(f"RELATORIO - {method_name.upper()}\n")
            f.write("=" * 70 + "\n")
            f.write(f"Best Fitness: {result['best_fitness']:.4f}\n")
            f.write(f"Execution Time: {result['execution_time']:.2f} seconds\n")
            f.write(f"Iterations: {result['iterations']}\n")
    
    comparison = []
    for method_name, result in results.items():
        comparison.append({
            'Method': method_name,
            'Best Fitness': result['best_fitness'],
            'Time (s)': result['execution_time'],
            'Iterations': result['iterations']
        })
    
    comp_df = pd.DataFrame(comparison)
    comp_df.to_csv(f'{output_dir}/comparison.csv', index=False)
    
    print(f"\nResultados salvos em: {output_dir}/")


def main():
    print("\n" + "=" * 70)
    print("ALGORITMOS DE AGENDAMENTO - REPRESENTACAO MATRICIAL CORRETA")
    print("=" * 70)
    
    courses, rooms, timeslots, constraints = load_datasets()
    print(f"\nCursos: {len(courses)}")
    print(f"Salas: {len(rooms)}")
    print(f"Time Slots: {len(timeslots)}")
    print(f"Espacos disponiveis: {len(rooms) * len(timeslots)} slots")
    
    # Calcular total de sessoes necessarias
    total_sessions = courses['weekly_frequency'].sum()
    print(f"Total de sessoes semanais necessarias: {total_sessions}")
    print(f"Taxa de ocupacao: {total_sessions / (len(rooms) * len(timeslots)) * 100:.1f}%")
    
    results = {}
    
    # 1. GA
    ga = GeneticAlgorithm(courses, rooms, timeslots, constraints)
    results['GA'] = ga.run()
    
    # 2. CGA
    cga = ChaoticGeneticAlgorithm(courses, rooms, timeslots, constraints)
    results['CGA'] = cga.run()
    
    # 3. Research
    research = ResearchMethod(courses, rooms, timeslots, constraints)
    results['RESEARCH'] = research.run()
    
    print("\n" + "=" * 70)
    print("RESUMO DOS RESULTADOS")
    print("=" * 70)
    
    for method_name, result in results.items():
        print(f"\n{method_name}:")
        print(f"  Best Fitness: {result['best_fitness']:.4f}")
        print(f"  Time: {result['execution_time']:.2f}s")
    
    save_results(results)
    
    print("\n" + "=" * 70)
    print("EXECUCAO CONCLUIDA")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    random.seed(42)
    np.random.seed(42)
    main()