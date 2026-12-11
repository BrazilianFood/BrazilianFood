# 09 | Vírus e guardiões | cor: vermelho | humor: tensao

## c09a | Cornell, 1988
@capitulo {"num": 9, "titulo": "Vírus e guardiões", "anos": "1988–2017"}

@ano {"ano": 1988, "local": "Universidade Cornell, Nova York", "a2": "us", "data": "2 de novembro"}
Uma rede construída para não ter centro também não tem porteiro. Na noite de 2 de novembro de 1988, um estudante de pós-graduação da Universidade Cornell, Robert Tappan Morris, soltou na internet um programa que se copiava sozinho de computador em computador.

@pessoa {"nome": "Robert Tappan Morris", "papel": "Autor do primeiro worm a se espalhar pela internet", "local": "Ithaca, Nova York", "a2": "us", "ano": "1988"}
Ele disse depois que queria medir o tamanho da rede. Mas um erro fez o programa se reproduzir rápido demais. Em poucas horas, milhares de computadores de universidades e centros militares ficaram lentos até parar.

@frase {"texto": "Cerca de 1 em cada 10 computadores da internet.", "destaque": ["10"]}
Estima-se que cerca de seis mil máquinas foram atingidas, algo como um décimo de toda a internet da época. Morris foi a primeira pessoa condenada pela lei americana de fraude e abuso de computadores. Anos depois, virou professor do MIT.

## c09b | Manila, 2000
@globo {"foco": [121, 14.6], "zoom": 4.5, "destaque": ["ph"], "pinos": [["Manila", 120.98, 14.6]]}
Em maio de 2000, milhões de pessoas abriram um e-mail com um assunto irresistível: eu te amo, em inglês. O anexo apagava arquivos e se reenviava para todos os contatos da vítima.

@pessoa {"nome": "Onel de Guzman", "papel": "Autor do vírus ILOVEYOU", "local": "Manila, Filipinas", "a2": "ph", "ano": "2000"}
O autor era um estudante filipino de vinte e quatro anos, Onel de Guzman, que tinha escrito o programa para roubar senhas de acesso discado à internet, porque não tinha dinheiro para pagar. Como as Filipinas ainda não tinham lei contra crimes de computador, ele nunca foi condenado.

## c09c | O segredo de Kaminsky
@pessoa {"nome": "Dan Kaminsky", "papel": "Pesquisador de segurança", "local": "Seattle, EUA", "a2": "us", "ano": "2008"}
Do outro lado estão os guardiões. Em 2008, um pesquisador de segurança chamado Dan Kaminsky descobriu uma falha no sistema de nomes, o DNS de Mockapetris, que permitiria desviar o tráfego de quase qualquer site para endereços falsos.

@frase {"texto": "Consertar a internet em segredo.", "destaque": ["segredo"]}
Em vez de publicar a descoberta, Kaminsky reuniu discretamente os fabricantes dos principais programas de DNS. Eles prepararam a correção juntos e a lançaram no mesmo dia, antes que os criminosos soubessem do problema.

## c09e | O coração que sangrava
@ano {"ano": 2014, "local": "Mountain View e Oulu, Finlândia", "a2": "fi", "data": "7 de abril"}
Em 2014, dois grupos que não se conheciam acharam a mesma falha quase ao mesmo tempo. Um era Neel Mehta, engenheiro de segurança do Google. O outro era uma equipe da Codenomicon, uma empresa finlandesa que testava programas atacando-os de propósito.

@pessoa {"nome": "Neel Mehta", "papel": "Engenheiro de segurança do Google", "local": "Mountain View, EUA", "a2": "us", "ano": "2014"}
Mehta lia, linha por linha, o código do OpenSSL, o programa que tranca a conexão entre o navegador e boa parte dos sites. Encontrou um erro que permitia a qualquer um pedir ao servidor um pedaço da sua memória, onde podiam estar senhas e chaves secretas. A falha ganhou o nome de Heartbleed, coração que sangra.

@frase {"texto": "Onze pessoas cuidavam do cadeado da internet.", "destaque": ["Onze"]}
O erro estava no código desde 2012 e afetava cerca de dezessete por cento dos servidores seguros do mundo. O OpenSSL era mantido por cerca de onze pessoas, a maioria voluntária. Depois do susto, empresas de tecnologia passaram a financiar projetos de código aberto que sustentam a rede.

## c09d | Um domínio de dez dólares
@ano {"ano": 2017, "local": "Ilfracombe, Inglaterra", "a2": "gb", "data": "12 de maio"}
Em 12 de maio de 2017, um programa chamado WannaCry começou a sequestrar computadores no mundo inteiro, trancando os arquivos e pedindo resgate. Hospitais do sistema de saúde britânico tiveram de desmarcar cirurgias.

@pessoa {"nome": "Marcus Hutchins", "papel": "Pesquisador de segurança", "local": "Ilfracombe, Inglaterra", "a2": "gb", "ano": "2017"}
Num quarto na casa dos pais, numa cidade litorânea do sudoeste da Inglaterra, um jovem de vinte e dois anos chamado Marcus Hutchins analisava o código e reparou num endereço de site estranho, que ninguém tinha registrado. Ele registrou o domínio por pouco mais de dez dólares.

@terminal {"linhas": ["> whois iuqerfsodp9ifjaposdfjhgosurijfaewrwergwea.com", "Domínio disponível", "> registrar domínio ... OK", "WannaCry: propagação interrompida"], "local": "12/05/2017"}
Sem saber, ele tinha acionado um botão de desligar escondido no próprio vírus. A propagação parou. Um rapaz no quarto, com um cartão de crédito, freou um ataque que tinha atingido centenas de milhares de computadores em mais de cento e cinquenta países.

@pessoa {"nome": "Chen Zhaojun", "papel": "Pesquisador de segurança da Alibaba Cloud", "local": "Hangzhou, China", "a2": "cn", "ano": "2021"}
Em 24 de novembro de 2021, um pesquisador da Alibaba Cloud chamado Chen Zhaojun mandou um e-mail para a fundação Apache. Ele tinha achado uma falha no Log4j, uma pequena peça de programa que anota o que acontece dentro de milhões de sistemas.

@terminal {"linhas": ["Para: Apache Logging Services", "Assunto: falha de segurança no Log4j", "> a vulnerabilidade tem grande impacto", "> 9/12/2021: a falha vira pública"], "local": "24/11/2021"}
A falha estava ali desde 2013. Bastava escrever uma linha de texto num lugar que fosse anotado, um campo de busca, um nome de usuário, para tomar o controle do servidor. Quem corria para consertar era a equipe do Log4j: dezesseis voluntários, sem salário, espalhados por quase todos os fusos horários do planeta.

@frase {"texto": "A internet é tão segura quanto as pessoas que cuidam dela.", "destaque": ["pessoas"]}
A segurança da internet continua assim: depende de milhares de pessoas, muitas delas voluntárias, que encontram falhas, avisam quem precisa e consertam antes que alguém as use.
