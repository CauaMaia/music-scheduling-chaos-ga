# 🎵 Music Course Scheduling with Chaotic Genetic Algorithms

> **Implementação acadêmica de algoritmos genéticos caóticos para otimização de agendamento de cursos de música**

Replicação fiel do artigo: *"Optimizing music course scheduling with real number encoding and chaos genetic algorithm"* (Shu Li, 2025, Systems and Soft Computing, Volume 7, 200251)

---

## 📋 Sobre o Projeto

Este projeto implementa três algoritmos de otimização para resolver o problema complexo de agendamento de cursos de música, considerando múltiplas restrições hard e soft.

### Problema Real
- **608 cursos** → **810 sessões semanais**
- **18 turmas**, **15 professores**, **27 disciplinas**
- **32 salas**, **25 timeslots** (800 slots)
- **Taxa de ocupação**: 101.2%

---

## 🧬 Algoritmos Implementados

| Algoritmo | Fitness | Tempo | Melhoria |
|-----------|---------|-------|----------|
| **CGA** 🏆 | **14.06** | 104s | **+18.92%** |
| Research ⚡ | 13.52 | **94.83s** | +10.42% |
| GA | 13.03 | 229s | +5.87% |

✅ **Todos com 0 violações de restrições hard**

---

## 🚀 Instalação Rápida

```bash
git clone https://github.com/seu-usuario/music-scheduling-chaos-ga.git
cd music-scheduling-chaos-ga
pip install -r requirements.txt
python generate_dataset_fixed.py
python algorithms_complete.py
python generate_graphs_styled.py
```

---

## 📊 Resultados

- ✅ **CGA**: Melhor qualidade (+18.92%)
- ⚡ **Research**: Mais rápido (58.6% ganho vs GA)
- 📈 **8 gráficos profissionais** estilo artigo
- 📚 **2 documentos acadêmicos** completos

---

## 📁 Estrutura

```
├── generate_dataset_fixed.py      # Gera dados
├── algorithms_complete.py         # Roda algoritmos
├── generate_graphs_styled.py      # Gera gráficos
├── datasets/                      # CSV gerados
├── results/                       # Resultados + gráficos
└── docs/                          # Documentação
```

---

## 📖 Citação

```bibtex
@article{li2025optimizing,
  title={Optimizing music course scheduling with real number encoding and chaos genetic algorithm},
  author={Li, Shu},
  journal={Systems and Soft Computing},
  volume={7},
  pages={200251},
  year={2025}
}
```

---
