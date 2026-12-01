
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.db.models import Q
from functools import wraps
from .forms import AgendamentoForm
from .models import Agendamento
from datetime import date


# ==========================================
# VERIFICAR SE É ADMINISTRADOR
# ==========================================

def admin_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):

        if not request.session.get('matricula'):
            return redirect('acesso')

        if request.session.get('tipo_usuario') != 'admin':
            messages.error(
                request,
                'Você não tem permissão para acessar essa página.'
            )
            return redirect('home')

        return view_func(request, *args, **kwargs)

    return wrapper


# ==========================================
# PÁGINA DE TAREFAS
# ==========================================

def tarefas(request):
    return render(request, 'tarefas.html')


# ==========================================
# AGENDAMENTO
# ==========================================

def agendar(request):

    if request.method == 'POST':
        form = AgendamentoForm(request.POST)

        if form.is_valid():
            form.save()

            request.session['agendamento_confirmado'] = True

            return redirect('sucesso')

    else:
        form = AgendamentoForm()

    agendamentos_futuros = Agendamento.objects.filter(
        data__gte=date.today()
    ).order_by('data', 'hora_inicio')

    return render(request, 'agendar.html', {
        'form': form,
        'agendamentos': agendamentos_futuros
    })


# ==========================================
# PÁGINA DE SUCESSO
# ==========================================

def sucesso(request):

    if not request.session.pop('agendamento_confirmado', False):
        return redirect('agendar')

    return render(request, 'sucesso.html')


# ==========================================
# LISTAR AGENDAMENTOS (SOMENTE ADMIN)
# ==========================================

@admin_required
def lista_agendamentos(request):

    pesquisa = request.GET.get('pesquisa', '').strip()

    agendamentos = Agendamento.objects.all().order_by(
        '-data', 'hora_inicio'
    )

    if pesquisa:
        agendamentos = agendamentos.filter(
            Q(nome_responsavel__icontains=pesquisa) |
            Q(matricula__icontains=pesquisa)
        )

    return render(request, 'lista_agendamentos.html', {
        'agendamentos': agendamentos,
        'pesquisa': pesquisa
    })


# ==========================================
# EDITAR AGENDAMENTO (SOMENTE ADMIN)
# ==========================================

@admin_required
def editar_agendamento(request, id):

    agendamento = get_object_or_404(
        Agendamento,
        id=id
    )

    if request.method == 'POST':
        form = AgendamentoForm(
            request.POST,
            instance=agendamento
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Agendamento atualizado com sucesso!'
            )

            return redirect('lista_agendamentos')

    else:
        form = AgendamentoForm(instance=agendamento)

    return render(request, 'editar_agendamento.html', {
        'form': form,
        'agendamento': agendamento
    })


# ==========================================
# EXCLUIR AGENDAMENTO (SOMENTE ADMIN)
# ==========================================

@admin_required
@require_POST
def excluir_agendamento(request, id):

    agendamento = get_object_or_404(
        Agendamento,
        id=id
    )

    agendamento.delete()

    messages.success(
        request,
        'Agendamento excluído com sucesso.'
    )

    return redirect('lista_agendamentos')
