"""Monta o arquivo do dashboard "Disponibilidade" a partir do CSV publicado das respostas do formulário.

Regra do Neto: o pessoal informa pelo app (botão "Minha disponibilidade") os cultos em que NÃO pode ser escalado.
As respostas ficam só na planilha Google dele; este script NÃO grava nada no repositório (que é público).

Uso:
  python3 -I automacao/disponibilidade.py --csv /tmp/disp.csv --saida /mnt/user-data/outputs/ds/disponibilidade_<ts>.json

A planilha de respostas é PRIVADA (não publicada; regra do Neto, 04/12). Leia o CSV no navegador do app do Claude, logado na conta
Google do Neto: abra a planilha (docs.google.com/spreadsheets/d/1AuT5p1HKDHA3PINmiy7I9S6yZPEGOm8-PoyHvqfVrBs) e, nessa aba, rode
  await (await fetch('/spreadsheets/d/1AuT5p1HKDHA3PINmiy7I9S6yZPEGOm8-PoyHvqfVrBs/gviz/tq?tqx=out:csv&gid=745259823&t='+Date.now(),{credentials:'include'})).text()
NUNCA publique a planilha na web nem coloque respostas/motivos no repositório (público).
Formulário (para editar as datas do mês): https://docs.google.com/forms/d/1G9rxlKOxbgyVrnpOsh7E6efeIpchsjF11ZZddvjokM4/edit
"""
import argparse
import csv
import datetime
import io
import json
import os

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
    ap.add_argument('--repo', default='.', help='pasta do repositório (lê dados/disponibilidade_cultos.json)')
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
    # REGRA DO NETO (04/12/2026): o Pr. Levi NUNCA pode no SEGUNDO DOMINGO do mês (culto de Ceia, precisa estar liberado),
    # mesmo que não responda nada; se ele mandar outras datas, valem as dele + o segundo domingo.
    try:
        cfg = json.load(open(os.path.join(a.repo, 'dados/disponibilidade_cultos.json'), encoding='utf8'))
        doms = sorted((c for c in cfg['cultos'] if c['rotulo'].startswith('Dom')), key=lambda c: c['data'])
        seg = doms[1]['rotulo'] if len(doms) > 1 else ''
    except (OSError, ValueError, KeyError):
        seg = ''
    if seg:
        MOT = 'culto de Ceia, precisa estar liberado'
        lv = ultimas.get('Pr. Levi')
        if not lv:
            ultimas['Pr. Levi'] = {'nome': 'Pr. Levi', 'respondeu': 'Sim', 'enviado': '', 'nao_pode': seg, 'obs': seg + ': ' + MOT + ' (regra fixa; ele não respondeu)'}
        else:
            dias = [] if lv['nao_pode'] == 'Pode em todos' else [d.strip() for d in lv['nao_pode'].split(',') if d.strip()]
            if seg not in dias:
                dias.append(seg)
                lv['obs'] = ((lv['obs'] + ' · ') if lv['obs'] else '') + seg + ': ' + MOT + ' (regra fixa)'
            lv['nao_pode'] = ', '.join(sorted(dias, key=lambda d: d[4:6] + d[7:9] if len(d) > 8 else d))
    rows = [ultimas.get(n) or {'nome': n, 'respondeu': 'Não', 'enviado': '', 'nao_pode': '', 'obs': ''} for n in NOMES]
    rows += [v for k, v in ultimas.items() if k not in NOMES]
    json.dump(rows, open(a.saida, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print(json.dumps({'responderam': sum(r['respondeu'] == 'Sim' for r in rows), 'faltam': [r['nome'] for r in rows if r['respondeu'] == 'Não']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
