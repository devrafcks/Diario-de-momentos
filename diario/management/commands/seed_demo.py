import random
from datetime import timedelta
from pathlib import Path

from django.conf import settings

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from diario.models import Diario, Pessoa, Tag

# fotos de exemplo em media/foto/demo/ (retratos livres do randomuser.me)
PESSOAS = [
    ('Marina Duarte', 'marina'), ('Caio Albuquerque', 'caio'), ('Lívia Moretti', 'livia'),
    ('Otávio Rangel', 'otavio'), ('Bianca Sales', 'bianca'), ('Henrique Paiva', 'henrique'),
    ('Júlia Fontana', 'julia'), ('Rafaela Cunha', 'rafaela'), ('Téo Barcellos', 'teo'), ('Dona Cida', 'cida'),
]

MOMENTOS = [
    ('Café da manhã sem pressa', 'Acordei cedo, passei um café coado e fiquei na varanda vendo o bairro acordar. Pequenas manhãs assim fazem a semana inteira parecer mais leve.', ['rotina', 'gratidão']),
    ('Trilha até o mirante', 'Subimos a trilha devagar, parando para fotos. Lá em cima o vento era forte e a vista compensou cada degrau.', ['natureza', 'amigos']),
    ('Primeiro dia no projeto novo', 'Reunião de kickoff, muitas ideias no quadro e aquela mistura de ansiedade e empolgação. Saí com uma lista enorme de tarefas e vontade de começar.', ['trabalho']),
    ('Almoço de domingo', 'Macarronada, conversa alta e a mesa cheia. Ninguém tinha pressa de levantar.', ['família']),
    ('Show no parque', 'Fim de tarde com música ao vivo, canga na grama e pipoca. Voltamos cantando no carro.', ['amigos', 'música']),
    ('Corrida de 5 km', 'Bati meu melhor tempo! Ainda dói tudo, mas a sensação de terminar foi ótima.', ['saúde', 'conquista']),
    ('Tarde de chuva e livro', 'Chuva o dia todo, chá quente e terminei o livro que estava enrolando há meses. Final surpreendente.', ['leitura', 'rotina']),
    ('Viagem para a serra', 'Estrada bonita, neblina na chegada e fondue à noite. A pousada tinha uma lareira que ninguém queria largar.', ['viagem', 'família']),
    ('Apresentação para o cliente', 'Deu tudo certo na apresentação. Recebemos elogios e alguns ajustes, nada assustador.', ['trabalho', 'conquista']),
    ('Aniversário surpresa', 'Organizamos tudo em segredo por duas semanas. A cara de surpresa valeu cada mensagem escondida.', ['amigos', 'celebração']),
    ('Feira de domingo', 'Pastel, caldo de cana e frutas fresquinhas. Voltei com mais sacolas do que planejava.', ['rotina', 'comida']),
    ('Aula de cerâmica', 'Minha primeira tigela saiu torta, mas é minha. Já quero voltar na próxima semana.', ['hobby', 'aprendizado']),
    ('Pôr do sol na praia', 'Sentamos na areia até o céu ficar laranja e depois roxo. Ninguém falou nada por uns bons minutos.', ['viagem', 'natureza']),
    ('Noite de jogos', 'Rodada de jogos de tabuleiro que terminou depois da meia-noite. Muitas risadas e uma revanche marcada.', ['amigos']),
    ('Consulta de rotina', 'Exames em dia e tudo certo. Fiquei aliviado e aproveitei para caminhar na volta.', ['saúde']),
    ('Receita nova', 'Testei um risoto de abóbora com sálvia. Ficou melhor do que esperava e virou pedido da casa.', ['comida', 'família']),
    ('Curso concluído', 'Terminei o curso online que comecei em janeiro. Certificado salvo e cabeça cheia de ideias.', ['aprendizado', 'conquista']),
    ('Passeio de bicicleta', 'Pedalamos pela orla até o farol. Paramos para uma água de coco no caminho.', ['saúde', 'amigos']),
    ('Visita à vó', 'Tarde inteira ouvindo histórias antigas e comendo bolo de fubá. Prometi voltar mais vezes.', ['família', 'gratidão']),
    ('Mudança de móveis', 'Reorganizamos a sala inteira. Parece outra casa, mais clara e aconchegante.', ['casa']),
    ('Cinema no meio da semana', 'Sessão quase vazia, pipoca grande e um filme que rendeu conversa no caminho de volta.', ['amigos', 'cultura']),
    ('Plantei temperos', 'Manjericão, alecrim e cebolinha na janela da cozinha. Vamos ver quanto tempo sobrevivem.', ['casa', 'natureza']),
    ('Entrega importante', 'Sprint fechada no prazo. A equipe comemorou com pizza no fim do expediente.', ['trabalho', 'celebração']),
    ('Museu e café', 'Exposição nova no museu e depois um café numa livraria. Programa perfeito para um sábado nublado.', ['cultura', 'rotina']),
    ('Acampamento', 'Barraca montada, fogueira acesa e céu cheio de estrelas. Dormi pouco e não me arrependo.', ['viagem', 'natureza', 'amigos']),
    ('Dia de faxina', 'Casa limpa, roupas doadas e playlist animada. Cansativo, mas a sensação de leveza é ótima.', ['casa', 'rotina']),
    ('Meditação de 10 minutos', 'Retomei o hábito de meditar antes de dormir. Hoje foi mais fácil desligar a cabeça.', ['saúde', 'gratidão']),
    ('Reencontro da turma', 'Dez anos de formatura. Parecia que ninguém tinha mudado, só as histórias ficaram melhores.', ['amigos', 'celebração']),
]


class Command(BaseCommand):
    help = 'Apaga os dados atuais e cria pessoas e anotações de demonstração.'

    def add_arguments(self, parser):
        parser.add_argument('--total', type=int, default=48, help='Quantidade de anotações (padrão: 48)')
        parser.add_argument('--seed', type=int, default=42, help='Semente aleatória para resultados repetíveis')

    @transaction.atomic
    def handle(self, *args, **options):
        rnd = random.Random(options['seed'])
        Diario.objects.all().delete()
        Pessoa.objects.all().delete()
        Tag.objects.all().delete()

        pessoas = []
        for nome, arquivo in PESSOAS:
            foto = f'foto/demo/{arquivo}.jpg'
            if not (Path(settings.MEDIA_ROOT) / foto).exists():
                foto = ''
            pessoas.append(Pessoa.objects.create(nome=nome, foto=foto))
        agora = timezone.localtime()
        total = options['total']

        for i in range(total):
            titulo, texto, tags = MOMENTOS[i % len(MOMENTOS)]
            # mais anotações nos meses recentes para o gráfico ter tendência
            dias_atras = int((rnd.random() ** 1.6) * 300)
            data = (agora - timedelta(days=dias_atras)).replace(
                hour=rnd.randint(7, 22), minute=rnd.choice([0, 10, 15, 25, 30, 40, 45, 50]), second=0, microsecond=0)
            if data > agora:
                data -= timedelta(days=1)

            diario = Diario.objects.create(titulo=titulo, texto=texto)
            Diario.objects.filter(pk=diario.pk).update(create_at=data)
            diario.set_tags(tags)
            diario.pessoas.add(*rnd.sample(pessoas, rnd.choice([0, 1, 1, 2, 2, 3])))

        self.stdout.write(self.style.SUCCESS(f'{len(pessoas)} pessoas e {total} anotações criadas.'))
