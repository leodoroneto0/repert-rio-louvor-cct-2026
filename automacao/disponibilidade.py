"""Monta o arquivo do dashboard "Disponibilidade" a partir do CSV publicado das respostas do formulário.

Regra do Neto: o pessoal informa pelo app (botão "Minha disponibilidade") os cultos em que NÃO pode ser escalado.
As respostas ficam só na planilha Google dele; este script NÃO grava nada no repositório (que é público).

Uso:
  python3 -I automacao/disponibilidade.py --csv /tmp/disp.csv --saida /mnt/user-data/outputs/ds/disponibilidade_<ts>.json

A planilha de respostas é PRIVADA (não publicada; regra do Neto, 04/12). Leia o CSV no navegador do app do Claude, logado na conta
Google do Neto: abra a planilha (docs.google.com/spreadsheets/d/1Mf3sQfILLJd1Mlgqmj2RUaAkg9Z0i3GJNdJKvqftriI) e, nessa aba, rode
  await (await fetch('/spreadsheets/d/1Mf3sQfILLJd1Mlgqmj2RUaAkg9Z0i3GJNdJKvqftriI/gviz/tq?tqx=out:csv&gid=2105135219&t='+Date.now(),{credentials:'include'})).text()
NUNCA publique a planilha na web nem coloque respostas/motivos no repositório (público).
Formulário (para editar as datas do mês): https://docs.google.com/forms/d/1G9rxlKOxbgyVrnpOsh7E6efeIpchsjF11ZZddvjokM4/edit
"""
import argparse
import csv
import datetime
import io
import json

# mesma lista do formulário (pergunta "Seu nome")
NOMES = ['Ana', 'Andrey', 'Bia', 'Bianca', 'Cadu', 'Daniel', 'Débora', 'Léo', 'Lucas', 'Marcelo', 'Marianne',
         'Neto', 'Pr. Levi', 'Pra. Iraci', 'Samuel', 'Talita', 'Wesley']


def quando(s):
    """'01/12/2026 12:58:03' -> '2026-12-01 12:58'"""
    try:
        return datetime.datetime.strptime(s.strip(), '%d/%m/%Y %H:%M:%S').strftime('%Y-%m-%d %H:%M')
    except ValueError:
        return s.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--csv', required=True)
    ap.add_argument('--saida', required=True)
    ap.add_argument('--desde', default='', help='ignora respostas antes desta data (AAAA-MM-DD), p.ex. de um mês anterior')
    a = ap.parse_args()
    linhas = list(csv.reader(io.StringIO(open(a.csv, encoding='utf8').read())))
    ultimas = {}
    for r in linhas[1:]:
        if len(r) < 3 or not r[1].strip():
            continue
        em = quando(r[0])
        if a.desde and em[:10] < a.desde:
            continue
        nome = r[1].strip()
        if nome not in ultimas or em >= ultimas[nome]['enviado']:
            dias = [d.strip() for d in r[2].split(',') if d.strip()]
            ultimas[nome] = {'nome': nome, 'respondeu': 'Sim', 'enviado': em,
                             'nao_pode': 'Pode em todos' if dias == ['Posso em todos'] or not dias else ', '.join(d for d in dias if d != 'Posso em todos'),
                             'obs': (r[3] if len(r) > 3 else '').strip()}
    rows = [ultimas.get(n) or {'nome': n, 'respondeu': 'Não', 'enviado': '', 'nao_pode': '', 'obs': ''} for n in NOMES]
    rows += [v for k, v in ultimas.items() if k not in NOMES]
    json.dump(rows, open(a.saida, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print(json.dumps({'responderam': sum(r['respondeu'] == 'Sim' for r in rows), 'faltam': [r['nome'] for r in rows if r['respondeu'] == 'Não']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
