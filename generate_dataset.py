"""
GERADOR DE DATASET SINTETICO - AGENDAMENTO DE CURSOS DE MUSICA
Baseado no artigo: Shu Li (2025) - Systems and Soft Computing

INSTRUCOES DE USO:
1. Salve este arquivo como: generate_dataset.py
2. Instale as dependencias: pip install pandas numpy
3. Execute: python generate_dataset.py
4. Os dados serao salvos na pasta 'datasets/'

REQUISITOS:
- Python 3.6+
- pandas
- numpy
"""

import pandas as pd
import numpy as np
import random
import json
import os
from datetime import datetime

random.seed(42)
np.random.seed(42)

class MusicCourseDatasetGenerator:
    def __init__(self):
        self.num_teachers = 15
        self.num_disciplines = 27
        self.num_classes = 18
        self.num_rooms = 32
        self.num_courses = 608
        self.days = 5
        self.periods_per_day = 5
        self.total_timeslots = self.days * self.periods_per_day
        
        self.discipline_names = [
            "Teoria Musical Basica", "Teoria Musical Avancada",
            "Historia da Musica I", "Historia da Musica II",
            "Acustica", "Percepcao Musical",
            "Harmonia I", "Harmonia II",
            "Contraponto", "Analise Musical",
            "Piano I", "Piano II", "Piano III",
            "Violino I", "Violino II",
            "Violao", "Guitarra",
            "Canto I", "Canto II",
            "Tecnica Vocal", "Regencia",
            "Composicao I", "Composicao II",
            "Arranjo Musical", "Producao Musical",
            "Musica de Camara", "Pratica de Conjunto"
        ]
        
        self.teacher_names = [
            "Prof. Silva", "Prof. Santos", "Prof. Costa",
            "Prof. Oliveira", "Prof. Ferreira", "Prof. Rodrigues",
            "Prof. Almeida", "Prof. Nascimento", "Prof. Lima",
            "Prof. Araujo", "Prof. Fernandes", "Prof. Carvalho",
            "Prof. Ribeiro", "Prof. Martins", "Prof. Pereira"
        ]
        
        self.room_types = {
            'regular': 10,
            'multimedia': 7,
            'instrument': 2,
            'rehearsal': 2,
            'large': 11
        }
        
    def generate_teachers(self):
        teachers = []
        
        disciplines_per_teacher = {
            0: ["Teoria Musical Basica", "Teoria Musical Avancada", "Percepcao Musical"],
            1: ["Piano I", "Piano II", "Piano III"],
            2: ["Violino I", "Violino II", "Musica de Camara"],
            3: ["Historia da Musica I", "Historia da Musica II"],
            4: ["Harmonia I", "Harmonia II", "Contraponto"],
            5: ["Canto I", "Canto II", "Tecnica Vocal"],
            6: ["Violao", "Guitarra"],
            7: ["Composicao I", "Composicao II", "Arranjo Musical"],
            8: ["Acustica", "Producao Musical"],
            9: ["Regencia", "Pratica de Conjunto"],
            10: ["Analise Musical", "Harmonia I"],
            11: ["Piano I", "Musica de Camara"],
            12: ["Canto I", "Tecnica Vocal"],
            13: ["Composicao I", "Arranjo Musical"],
            14: ["Violino I", "Pratica de Conjunto"]
        }
        
        for i in range(self.num_teachers):
            teachers.append({
                'teacher_id': f'T{i+1:02d}',
                'name': self.teacher_names[i],
                'disciplines': ';'.join(disciplines_per_teacher[i]),
                'max_hours_per_week': random.randint(15, 25)
            })
        
        return pd.DataFrame(teachers)
    
    def generate_disciplines(self):
        disciplines = []
        
        for i, name in enumerate(self.discipline_names):
            if any(word in name for word in ['Piano', 'Violino', 'Canto', 'Violao', 'Guitarra']):
                discipline_type = 'pratica'
                duration = random.choice([2, 3])
            elif any(word in name for word in ['Historia', 'Teoria', 'Acustica', 'Analise']):
                discipline_type = 'teoria'
                duration = 2
            else:
                discipline_type = 'apreciacao'
                duration = random.choice([2, 3])
            
            disciplines.append({
                'discipline_id': f'D{i+1:02d}',
                'name': name,
                'type': discipline_type,
                'duration': duration,
                'weekly_frequency': random.choices([1, 2], weights=[0.7, 0.3])[0]  # 70% freq=1, 30% freq=2
            })
        
        return pd.DataFrame(disciplines)
    
    def generate_rooms(self):
        rooms = []
        room_id = 1
        
        for room_type, count in self.room_types.items():
            for i in range(count):
                if room_type == 'large':
                    capacity = random.randint(80, 120)
                elif room_type == 'regular':
                    capacity = random.randint(30, 50)
                elif room_type == 'multimedia':
                    capacity = random.randint(40, 60)
                else:
                    capacity = random.randint(1, 15)
                
                campus = 1 if room_id <= 16 else 2
                
                equipment = []
                if room_type == 'multimedia':
                    equipment = ['projetor', 'som', 'computador']
                elif room_type == 'instrument':
                    equipment = random.choice([['piano'], ['violino'], ['guitarra']])
                elif room_type == 'rehearsal':
                    equipment = ['espelhos', 'som']
                elif room_type == 'large':
                    equipment = ['projetor', 'microfone']
                
                rooms.append({
                    'room_id': f'R{room_id:02d}',
                    'type': room_type,
                    'capacity': capacity,
                    'campus': campus,
                    'equipment': ';'.join(equipment) if equipment else 'basico'
                })
                room_id += 1
        
        return pd.DataFrame(rooms)
    
    def generate_classes(self):
        classes = []
        
        # Distribuicao: 1o ano (5), 2o ano (5), 3o ano (4), 4o ano (4) = 18 turmas
        turmas_config = [
            (1, 'Manha', 'A'), (1, 'Manha', 'B'), (1, 'Tarde', 'A'), 
            (1, 'Tarde', 'B'), (1, 'Noite', 'A'),
            (2, 'Manha', 'A'), (2, 'Manha', 'B'), (2, 'Tarde', 'A'), 
            (2, 'Tarde', 'B'), (2, 'Noite', 'A'),
            (3, 'Manha', 'A'), (3, 'Tarde', 'A'), 
            (3, 'Tarde', 'B'), (3, 'Noite', 'A'),
            (4, 'Manha', 'A'), (4, 'Tarde', 'A'), 
            (4, 'Tarde', 'B'), (4, 'Noite', 'A')
        ]
        
        for class_id, (year, shift, section) in enumerate(turmas_config, 1):
            num_students = random.randint(20, 45)
            
            classes.append({
                'class_id': f'C{class_id:02d}',
                'year': year,
                'shift': shift,
                'section': section,
                'num_students': num_students,
                'name': f'{year}o Ano - {shift} - Turma {section}'
            })
        
        return pd.DataFrame(classes)
    
    def generate_timeslots(self):
        timeslots = []
        days_names = ['Segunda', 'Terca', 'Quarta', 'Quinta', 'Sexta']
        period_times = [
            '08:00-10:00',
            '10:00-12:00',
            '14:00-16:00',
            '16:00-18:00',
            '19:00-21:00'
        ]
        
        slot_id = 1
        for day in range(self.days):
            for period in range(self.periods_per_day):
                timeslots.append({
                    'timeslot_id': f'D{slot_id}',
                    'day_number': day + 1,
                    'day_name': days_names[day],
                    'period': period + 1,
                    'time': period_times[period],
                    'efficiency_coef': round(random.uniform(0.7, 1.0), 2)
                })
                slot_id += 1
        
        return pd.DataFrame(timeslots)
    
    def generate_courses(self, teachers_df, disciplines_df, classes_df):
        courses = []
        course_id = 1
        
        teacher_disciplines = {}
        for _, teacher in teachers_df.iterrows():
            teacher_disciplines[teacher['teacher_id']] = teacher['disciplines'].split(';')
        
        while course_id <= self.num_courses:
            discipline = disciplines_df.sample(1).iloc[0]
            
            available_teachers = [
                tid for tid, discs in teacher_disciplines.items()
                if discipline['name'] in discs
            ]
            
            if not available_teachers:
                continue
            
            teacher_id = random.choice(available_teachers)
            class_info = classes_df.sample(1).iloc[0]
            weekly_freq = discipline['weekly_frequency']
            
            courses.append({
                'course_id': f'COURSE{course_id:04d}',
                'discipline_id': discipline['discipline_id'],
                'discipline_name': discipline['name'],
                'teacher_id': teacher_id,
                'class_id': class_info['class_id'],
                'num_students': class_info['num_students'],
                'duration': discipline['duration'],
                'weekly_frequency': weekly_freq,
                'type': discipline['type']
            })
            
            course_id += 1
        
        return pd.DataFrame(courses)
    
    def generate_constraints(self):
        constraints = {
            "hard_constraints": {
                "R1": {
                    "description": "Uma turma nao pode ter dois cursos ao mesmo tempo",
                    "penalty": "infinite"
                },
                "R2": {
                    "description": "Um professor nao pode dar duas aulas ao mesmo tempo",
                    "penalty": "infinite"
                },
                "R3": {
                    "description": "Uma sala nao pode ter dois cursos ao mesmo tempo",
                    "penalty": "infinite"
                }
            },
            "soft_constraints": {
                "f1_time_interval": {
                    "description": "Intervalo entre aulas do mesmo curso",
                    "weight": 0.7,
                    "coefficients": {
                        "same_day": 0.0,
                        "one_day_gap": 0.3,
                        "two_day_gap": 0.6,
                        "three_plus_gap": 0.9
                    }
                },
                "f2_course_distribution": {
                    "description": "Distribuicao uniforme de cursos",
                    "weight": 0.9
                },
                "f3_teacher_satisfaction": {
                    "description": "Satisfacao de horarios dos professores",
                    "weight": 0.0
                }
            },
            "algorithm_parameters": {
                "population_size": 100,
                "crossover_probability": 0.06,
                "mutation_probability": 0.02,
                "max_iterations": 300,
                "chaos_parameter_mu": 4
            }
        }
        
        return constraints
    
    def save_datasets(self, output_dir='datasets'):
        os.makedirs(output_dir, exist_ok=True)
        
        print("\nGerando datasets...")
        print("-" * 50)
        
        print("1/6 Gerando professores...")
        teachers_df = self.generate_teachers()
        teachers_df.to_csv(f'{output_dir}/teachers.csv', index=False)
        print(f"    -> {len(teachers_df)} professores gerados")
        
        print("2/6 Gerando disciplinas...")
        disciplines_df = self.generate_disciplines()
        disciplines_df.to_csv(f'{output_dir}/disciplines.csv', index=False)
        print(f"    -> {len(disciplines_df)} disciplinas geradas")
        
        print("3/6 Gerando salas...")
        rooms_df = self.generate_rooms()
        rooms_df.to_csv(f'{output_dir}/rooms.csv', index=False)
        print(f"    -> {len(rooms_df)} salas geradas")
        
        print("4/6 Gerando turmas...")
        classes_df = self.generate_classes()
        classes_df.to_csv(f'{output_dir}/classes.csv', index=False)
        print(f"    -> {len(classes_df)} turmas geradas")
        
        print("5/6 Gerando time slots...")
        timeslots_df = self.generate_timeslots()
        timeslots_df.to_csv(f'{output_dir}/timeslots.csv', index=False)
        print(f"    -> {len(timeslots_df)} time slots gerados")
        
        print("6/6 Gerando cursos...")
        courses_df = self.generate_courses(teachers_df, disciplines_df, classes_df)
        courses_df.to_csv(f'{output_dir}/courses.csv', index=False)
        print(f"    -> {len(courses_df)} cursos gerados")
        
        print("\nSalvando configuracao de restricoes...")
        constraints = self.generate_constraints()
        with open(f'{output_dir}/constraints.json', 'w', encoding='utf-8') as f:
            json.dump(constraints, f, indent=4, ensure_ascii=False)
        
        print("\nGerando relatorio...")
        self._generate_report(
            output_dir, teachers_df, disciplines_df, 
            rooms_df, classes_df, timeslots_df, courses_df
        )
        
        print("-" * 50)
        print(f"\nDatasets salvos em: {output_dir}/")
        print("\nArquivos gerados:")
        print("  - teachers.csv")
        print("  - disciplines.csv")
        print("  - rooms.csv")
        print("  - classes.csv")
        print("  - timeslots.csv")
        print("  - courses.csv")
        print("  - constraints.json")
        print("  - dataset_report.txt")
        
        return {
            'teachers': teachers_df,
            'disciplines': disciplines_df,
            'rooms': rooms_df,
            'classes': classes_df,
            'timeslots': timeslots_df,
            'courses': courses_df,
            'constraints': constraints
        }
    
    def _generate_report(self, output_dir, teachers_df, disciplines_df, 
                        rooms_df, classes_df, timeslots_df, courses_df):
        report = []
        report.append("=" * 70)
        report.append("RELATORIO DO DATASET DE AGENDAMENTO DE CURSOS DE MUSICA")
        report.append("=" * 70)
        report.append(f"Data de geracao: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Baseado em: Shu Li (2025) - Systems and Soft Computing")
        report.append("")
        
        report.append("RESUMO GERAL")
        report.append("-" * 70)
        report.append(f"Total de professores:  {len(teachers_df)}")
        report.append(f"Total de disciplinas:  {len(disciplines_df)}")
        report.append(f"Total de salas:        {len(rooms_df)}")
        report.append(f"Total de turmas:       {len(classes_df)}")
        report.append(f"Total de time slots:   {len(timeslots_df)}")
        report.append(f"Total de cursos:       {len(courses_df)}")
        report.append("")
        
        report.append("DISCIPLINAS POR TIPO")
        report.append("-" * 70)
        for dtype, count in disciplines_df['type'].value_counts().items():
            report.append(f"{dtype.capitalize():15s}: {count}")
        report.append("")
        
        report.append("SALAS POR TIPO")
        report.append("-" * 70)
        for rtype, count in rooms_df['type'].value_counts().items():
            report.append(f"{rtype.capitalize():15s}: {count}")
        report.append("")
        
        report.append("TURMAS POR ANO")
        report.append("-" * 70)
        for year, count in sorted(classes_df['year'].value_counts().items()):
            report.append(f"{year}o ano:          {count}")
        report.append("")
        
        report.append("ESTATISTICAS DE CURSOS")
        report.append("-" * 70)
        report.append(f"Media de alunos por curso: {courses_df['num_students'].mean():.1f}")
        report.append(f"Minimo de alunos:          {courses_df['num_students'].min()}")
        report.append(f"Maximo de alunos:          {courses_df['num_students'].max()}")
        report.append(f"Frequencia semanal media:  {courses_df['weekly_frequency'].mean():.2f}")
        report.append("")
        
        report.append("RESTRICOES CONFIGURADAS")
        report.append("-" * 70)
        report.append("Hard Constraints:")
        report.append("  R1: Turma nao pode ter 2 cursos simultaneos")
        report.append("  R2: Professor nao pode dar 2 aulas simultaneas")
        report.append("  R3: Sala nao pode ter 2 cursos simultaneos")
        report.append("")
        report.append("Soft Constraints:")
        report.append("  f1: Intervalo entre aulas (peso 0.7)")
        report.append("  f2: Distribuicao uniforme (peso 0.9)")
        report.append("  f3: Satisfacao professores (peso 0.0)")
        report.append("")
        
        report.append("PARAMETROS DO ALGORITMO")
        report.append("-" * 70)
        report.append("Tamanho da populacao:      100")
        report.append("Probabilidade de crossover: 0.06")
        report.append("Probabilidade de mutacao:   0.02")
        report.append("Iteracoes maximas:          300")
        report.append("Parametro caotico (mu):     4")
        report.append("")
        
        report.append("=" * 70)
        
        with open(f'{output_dir}/dataset_report.txt', 'w', encoding='utf-8') as f:
            f.write('\n'.join(report))


if __name__ == "__main__":
    print("\n")
    print("=" * 70)
    print("GERADOR DE DATASET SINTETICO - AGENDAMENTO DE CURSOS DE MUSICA")
    print("=" * 70)
    print("\n")
    
    generator = MusicCourseDatasetGenerator()
    datasets = generator.save_datasets(output_dir='datasets')
    
    print("\nDataset gerado com sucesso!")
    print("\nPara visualizar os dados:")
    print("  import pandas as pd")
    print("  df = pd.read_csv('datasets/courses.csv')")
    print("  print(df.head())")
    print("\n")