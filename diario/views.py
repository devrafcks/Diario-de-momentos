import logging
from datetime import datetime

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.db.models.functions import TruncMonth
from django.shortcuts import redirect, render
from django.utils import timezone

from diario.models import Diario, Pessoa, Tag

logger = logging.getLogger(__name__)

MESES = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez']


def _ultimos_meses(qtd=6):
    hoje = timezone.localdate().replace(day=1)
    meses = []
    ano, mes = hoje.year, hoje.month
    for _ in range(qtd):
        meses.append((ano, mes))
        mes -= 1
        if mes == 0:
            ano, mes = ano - 1, 12
    return list(reversed(meses))


def home(request):
    agora = timezone.localtime()
    total = Diario.objects.count()
    este_mes = Diario.objects.filter(create_at__year=agora.year, create_at__month=agora.month).count()

    por_mes = {
        (item['mes'].year, item['mes'].month): item['total']
        for item in Diario.objects.annotate(mes=TruncMonth('create_at')).values('mes').annotate(total=Count('id'))
        if item['mes']
    }
    meses = _ultimos_meses(12)
    grafico_meses = {
        'labels': [f'{MESES[m - 1]}/{str(a)[2:]}' for a, m in meses],
        'values': [por_mes.get((a, m), 0) for a, m in meses],
    }

    pessoas = Pessoa.objects.annotate(total=Count('diario')).order_by('-total', 'nome')
    grafico_pessoas = {
        'labels': [p.nome for p in pessoas],
        'values': [p.total for p in pessoas],
    }

    context = {
        'total': total,
        'total_pessoas': pessoas.count(),
        'este_mes': este_mes,
        'total_tags': Tag.objects.count(),
        'recentes': Diario.objects.order_by('-create_at').prefetch_related('tags', 'pessoas')[:4],
        'grafico_meses': grafico_meses,
        'grafico_pessoas': grafico_pessoas,
        'tem_pessoas': any(grafico_pessoas['values']),
    }
    return render(request, 'home.html', context)


def entradas(request):
    q = request.GET.get('q', '').strip()
    tag = request.GET.get('tag', '').strip()
    pessoa = request.GET.get('pessoa', '').strip()

    diarios = Diario.objects.order_by('-create_at').prefetch_related('tags', 'pessoas')
    if q:
        diarios = diarios.filter(Q(titulo__icontains=q) | Q(texto__icontains=q))
    if tag:
        diarios = diarios.filter(tags__nome=tag)
    if pessoa.isdigit():
        diarios = diarios.filter(pessoas__id=pessoa)
    diarios = diarios.distinct()

    pagina = Paginator(diarios, 6).get_page(request.GET.get('page'))
    filtros = request.GET.copy()
    filtros.pop('page', None)

    return render(request, 'entradas.html', {
        'pagina': pagina,
        'q': q,
        'tag': tag,
        'pessoa': pessoa,
        'tags': Tag.objects.order_by('nome'),
        'pessoas': Pessoa.objects.order_by('nome'),
        'filtros': filtros.urlencode(),
        'filtrando': bool(q or tag or pessoa),
    })


def escrever(request):
    if request.method == 'GET':
        return render(request, 'escrever.html', {
            'pessoas': Pessoa.objects.order_by('nome'),
            'tags': Tag.objects.order_by('nome'),
        })

    title = request.POST.get('title', '').strip()
    text = request.POST.get('text', '').strip()
    tags = [t.strip() for t in request.POST.get('tags', '').split(',') if t.strip()]
    people = request.POST.getlist('people')

    if not title or not text:
        messages.error(request, 'Preencha o título e o texto da anotação.')
        return redirect('escrever')

    try:
        diario = Diario.objects.create(titulo=title, texto=text)
        if tags:
            diario.set_tags(tags)
        diario.pessoas.add(*Pessoa.objects.filter(id__in=people))
    except Exception as e:
        logger.error(f'Erro ao salvar o diário: {e}')
        messages.error(request, 'Não foi possível salvar a anotação. Tente novamente.')
        return redirect('escrever')

    messages.success(request, f'Anotação "{title}" salva.')
    return redirect('entradas')


def cadastrar_pessoa(request):
    if request.method == 'GET':
        pessoas = Pessoa.objects.annotate(total=Count('diario')).order_by('nome')
        return render(request, 'pessoa.html', {'pessoas': pessoas})

    nome = request.POST.get('name', '').strip()
    foto = request.FILES.get('photo')
    if not nome:
        messages.error(request, 'Informe o nome da pessoa.')
        return redirect('cadastrar_pessoa')

    Pessoa.objects.create(nome=nome, foto=foto or '')
    messages.success(request, f'{nome} foi adicionado(a) às pessoas.')
    return redirect('cadastrar_pessoa')


def _data_param(request):
    try:
        return datetime.strptime(request.GET.get('data', ''), '%Y-%m-%d').date()
    except ValueError:
        return None


def dia(request):
    data = _data_param(request)
    if not data:
        messages.error(request, 'Escolha uma data válida.')
        return redirect('entradas')

    diarios = Diario.objects.filter(create_at__date=data).order_by('create_at').prefetch_related('tags', 'pessoas')
    return render(request, 'dia.html', {'diarios': diarios, 'total': diarios.count(), 'data': data})


def excluir_dia(request):
    data = _data_param(request)
    if request.method != 'POST' or not data:
        return redirect('entradas')

    removidas, _ = Diario.objects.filter(create_at__date=data).delete()
    messages.success(request, f'Anotações de {data:%d/%m/%Y} excluídas.')
    return redirect('entradas')
