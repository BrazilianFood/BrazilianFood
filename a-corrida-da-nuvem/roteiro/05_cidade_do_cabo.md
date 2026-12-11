# 05 | A nuvem nasce na Cidade do Cabo | cor: ciano | humor: curioso

## c05a | Um texto curto
@capitulo {"num": 5, "titulo": "A nuvem nasce na Cidade do Cabo", "anos": "2003–2010"}

@ano {"ano": 2003, "local": "Seattle, Washington", "a2": "us"}
No começo dos anos 2000, dentro da Amazon, os engenheiros reclamavam da mesma coisa: cada projeto novo levava meses só para conseguir servidores, redes e bancos de dados.

@pessoa {"nome": "Chris Pinkham", "papel": "Chefe de infraestrutura da Amazon", "local": "Seattle, EUA", "a2": "za", "ano": "2003"}
O chefe da infraestrutura era um sul-africano chamado Chris Pinkham. Anos antes, na África do Sul, ele tinha ajudado a criar um dos primeiros provedores de internet do país. Na Amazon, cuidava das redes e dos data centers do mundo inteiro.

@documento {"titulo": "Infraestrutura como serviço", "autor": "Benjamin Black e Chris Pinkham · Amazon · 2003", "nota": "padronizada, automatizada, vendida pela web"}
Em 2003, Pinkham e um engenheiro chamado Benjamin Black escreveram um texto curto. A proposta era tornar toda a infraestrutura padronizada e automática, controlada por programas. E, no fim, uma frase quase de passagem: talvez isso pudesse ser vendido para outras empresas.

@pessoa {"nome": "Andy Jassy", "papel": "Executivo que montou a AWS", "local": "Seattle, EUA", "a2": "us", "ano": "2003"}
Na mesma época, um executivo chamado Andy Jassy, que tinha sido assistente pessoal de Jeff Bezos, reuniu a diretoria para listar o que a equipe dele sabia fazer melhor do que ninguém. A resposta surpreendeu: rodar data centers baratos e confiáveis.

## c05b | Voltar para casa
@frase {"texto": "Eu quero voltar para casa.", "destaque": ["casa"]}
Aí entra um detalhe pessoal. Pinkham tinha acabado de ter o segundo filho e queria voltar para a Cidade do Cabo.

@globo {"foco": [18.42, -33.92], "zoom": 5, "destaque": ["za"], "pinos": [["Cidade do Cabo", 18.42, -33.92]]}
Bezos não queria perdê-lo. A saída foi um acordo: Pinkham voltaria para a África do Sul e, de lá, montaria uma equipe para construir um serviço de servidores virtuais alugados pela internet.

@foto {"chave": "cidade_do_cabo", "lon": 18.42, "lat": -33.92, "legenda": "Cidade do Cabo, África do Sul", "fallback": "mapa"}
Em dezembro de 2004, abriu na Cidade do Cabo um pequeno escritório de engenharia. Os servidores ficavam nos Estados Unidos. A equipe, liderada por Pinkham com Willem van Biljon e Chris Brown, ficava no outro lado do Atlântico.

@pessoa {"nome": "Willem van Biljon", "papel": "Coautor do EC2", "local": "Cidade do Cabo, África do Sul", "a2": "za", "ano": "2004"}
Van Biljon, formado na Universidade da Cidade do Cabo, escreveu o plano de negócios do serviço. Anos depois, um dos engenheiros resumiu o clima: "do nosso canto, não fazíamos ideia de que aquilo ia ficar tão grande".

## c05c | 2006
@ano {"ano": 2006, "local": "Amazon Web Services", "a2": "us"}
Em março de 2006, a Amazon lançou o S3, um serviço para guardar arquivos na internet. Em agosto, lançou o serviço feito na Cidade do Cabo: o EC2, computadores virtuais alugados por hora.

@terminal {"linhas": ["$ ec2-run-instances ami-0001", "INSTANCE  i-1a2b3c  pending", "INSTANCE  i-1a2b3c  running", "custo: US$ 0,10 por hora"], "local": "EC2 · agosto de 2006"}
De repente, um estudante com cartão de crédito podia ter, em minutos, o mesmo tipo de máquina que antes exigia um contrato, um técnico e semanas de espera. Pagava só pelas horas que usasse.

@frase {"texto": "Computação virou serviço público.", "destaque": ["serviço"]}
Van Biljon e Pinkham deixaram a Amazon ainda em 2006, o ano do lançamento. Em 2018, Andy Jassy reconheceu publicamente que a primeira versão do EC2 tinha sido construída na Cidade do Cabo.

@pessoa {"nome": "Drew Houston", "papel": "Cofundador do Dropbox", "local": "Cambridge, EUA", "a2": "us", "ano": "2007"}
Os primeiros clientes foram startups. Em 2007, um estudante do MIT chamado Drew Houston, cansado de esquecer o pendrive, criou o Dropbox guardando os arquivos dos usuários no S3 da Amazon. Em 2012, o Instagram tinha trinta milhões de usuários e apenas treze funcionários quando foi comprado pelo Facebook. Tudo rodava na nuvem da Amazon.

@ano {"ano": 2008, "local": "Netflix · Los Gatos, Califórnia", "a2": "us", "data": "agosto"}
Depois vieram as grandes. Em agosto de 2008, um defeito no banco de dados da Netflix parou o envio de DVDs por três dias. Os engenheiros da Netflix decidiram tirar tudo dos próprios data centers e mudar para a AWS. Yury Izrailevsky, que cuidava da engenharia de nuvem, conduziu a mudança. Ela levou sete anos e terminou em 2016.

@globo {"foco": [-20, 15], "zoom": 1.3, "pinos": [["Virgínia (2006)", -77.5, 39.0], ["Irlanda (2007)", -6.26, 53.35], ["São Paulo (2011)", -46.65, -23.55]], "arcos": [[-77.5, 39.0, -6.26, 53.35], [-77.5, 39.0, -46.65, -23.55]]}
A nuvem logo cruzou fronteiras. Em 2007, a AWS abriu a sua primeira região fora dos Estados Unidos, na Irlanda. Em 2011, chegou a São Paulo. Cada região é um conjunto de data centers que permite guardar os dados perto de quem os usa.

## c05d | Hangzhou, 2009
@pessoa {"nome": "Wang Jian", "papel": "Fundador do Alibaba Cloud", "local": "Hangzhou, China", "a2": "cn", "ano": "2009"}
Na China, quem teve a mesma ideia foi Wang Jian, um cientista da computação de Hangzhou que entrou no Alibaba em 2008 como arquiteto-chefe. Ele convenceu Jack Ma a construir, do zero, um sistema chinês de computação em nuvem.

@frase {"texto": "Um data center inteiro como um único computador.", "destaque": ["único"]}
O sistema se chamou Apsara, em chinês Feitian. A ideia era fazer milhares de computadores baratos funcionarem como um só. Levou mais de cinco anos para dar certo, com tantos defeitos que, quando enfim ficou estável, os engenheiros estranharam a falta de trabalho.

@ano {"ano": 2009, "local": "Hangzhou", "a2": "cn", "data": "11 de novembro"}
O Alibaba Cloud foi fundado em 2009. No mesmo ano, em 11 de novembro, o Alibaba fez a sua primeira grande promoção do Dia dos Solteiros, que viraria o maior dia de compras do planeta. Era exatamente o tipo de pico que só uma nuvem aguentaria.

## c05e | Os outros
@linha_tempo {"titulo": "A nuvem se espalha", "eventos": [["2006", "AWS lança S3 e EC2"], ["2008", "Google lança o App Engine"], ["2008", "Ray Ozzie anuncia o Windows Azure"], ["2009", "Wang Jian funda o Alibaba Cloud"], ["2010", "Azure entra em operação"]]}
O Google lançou o seu App Engine em 2008. Na Microsoft, o arquiteto-chefe Ray Ozzie anunciou no mesmo ano o Windows Azure, que entrou em operação em 2010. A nuvem tinha virado uma corrida.
