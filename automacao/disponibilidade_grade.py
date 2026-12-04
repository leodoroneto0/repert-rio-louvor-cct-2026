"""Gera a imagem em grade da disponibilidade do time (formato padrão aprovado pelo Neto em 04/12/2026).

Uso:
  python3 -I automacao/disponibilidade_grade.py --repo . --json <arquivo de disponibilidade.py> --saida /mnt/user-data/outputs/disp/disponibilidade_<mes>.png
Imprime em JSON o texto dos motivos para a mensagem que vai DEPOIS da imagem.

Envio pelo bot (padrão do Neto): 1) device_commit_files da imagem para
C:\\Users\\Cliente\\Documents\\Louvor CCT Claude\\disponibilidade\\ ; 2) telegram reply com files=[essa imagem] e texto curto
("📋 Disponibilidade — <Mês>/<ano>"); 3) SÓ DEPOIS, uma segunda mensagem com os motivos (texto impresso por este script).
Os dados (nomes, dias, motivos) NUNCA vão para o repositório (é público).
"""
import argparse, json, os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

MESES = ['Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho', 'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default='.')
    ap.add_argument('--json', required=True)
    ap.add_argument('--saida', required=True)
    a = ap.parse_args()
    cfg = json.load(open(os.path.join(a.repo, 'dados/disponibilidade_cultos.json'), encoding='utf8'))
    rows = json.load(open(a.json, encoding='utf8'))
    cultos = [c['rotulo'] for c in cfg['cultos']]
    ano, mes = map(int, cfg['mes'].split('-'))
    titulo = f'{MESES[mes - 1]}/{ano}'
    G, R, P, T = '#2fa37a', '#e0567b', '#c9c9c9', '#222'
    W, H = len(cultos), len(rows)
    resp = sum(r['respondeu'] == 'Sim' for r in rows)
    fig, ax = plt.subplots(figsize=(max(7.5, 3.2 + 1.0 * W), 0.42 * H + 2.4), dpi=170)
    ax.set_xlim(0, W + 3.2); ax.set_ylim(-1.6, H + 1.4); ax.axis('off')
    ax.text(0, H + 1.05, f'Disponibilidade — {titulo}', fontsize=15, fontweight='bold', color=T)
    ax.text(0, H + 0.55, f'{resp} de {H} responderam', fontsize=10, color='#666')
    for j, c in enumerate(cultos):
        ax.text(3.7 + j, H - 0.05, c.replace(' ', '\n'), ha='center', va='bottom', fontsize=9, fontweight='bold', color=T)
    motivos = []
    for i, r in enumerate(rows):
        y = H - 1 - i
        if i % 2 == 0: ax.add_patch(plt.Rectangle((0, y), W + 3.2, 1, color='#f4f4f4', lw=0))
        ax.text(0.1, y + 0.5, r['nome'], va='center', fontsize=10, color=T)
        nao = [d.strip() for d in r.get('nao_pode', '').split(',')] if r['respondeu'] == 'Sim' and r.get('nao_pode') != 'Pode em todos' else []
        if nao: motivos.append(f"• {r['nome']} — {', '.join(nao)}: {r.get('obs') or '(sem motivo)'}")
        for j, c in enumerate(cultos):
            x = 3.2 + j
            col, s = (P, '–') if r['respondeu'] != 'Sim' else ((R, '✗') if c in nao else (G, '✓'))
            ax.add_patch(FancyBboxPatch((x + 0.18, y + 0.15), 0.64, 0.7, boxstyle='round,pad=0,rounding_size=0.15', color=col, lw=0))
            ax.text(x + 0.5, y + 0.5, s, ha='center', va='center', fontsize=11, color='white', fontweight='bold')
    yl = -0.7
    for col, lab, x in [(G, 'pode', 0), (R, 'não pode', 1.3), (P, 'não respondeu', 3.0)]:
        ax.add_patch(FancyBboxPatch((x, yl), 0.4, 0.45, boxstyle='round,pad=0,rounding_size=0.1', color=col, lw=0))
        ax.text(x + 0.55, yl + 0.22, lab, va='center', fontsize=9, color=T)
    os.makedirs(os.path.dirname(a.saida), exist_ok=True)
    plt.savefig(a.saida, bbox_inches='tight', facecolor='white')
    texto = '📝 Motivos:\n' + ('\n'.join(motivos) if motivos else '• Ninguém marcou dia indisponível.')
    faltam = [r['nome'] for r in rows if r['respondeu'] != 'Sim']
    if faltam: texto += f"\n\n⏳ Faltam responder ({len(faltam)}): " + ', '.join(faltam)
    print(json.dumps({'legenda': f'📋 Disponibilidade — {titulo} ({resp} de {H} responderam)', 'texto_depois': texto + '\n\n🤖 Claude'}, ensure_ascii=False))


if __name__ == '__main__':
    main()
