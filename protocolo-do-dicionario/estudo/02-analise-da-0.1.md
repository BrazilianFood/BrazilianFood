# 2 · Análise da versão 0.1: o que pode ser melhorado

*Por ¶ Lexicógrafo. A leitura procurou três tipos de problema: regras que não dá para verificar, lacunas que quebram a lógica do próprio protocolo e coisas que faltam. Os pontos estão em ordem de importância.*

## Problemas estruturais

**1. O "conceito" do teste de atomicidade não está definido.**
O teste pergunta "sem isso, o conceito de Dicionário deixa de existir?". Mas o conceito só aparece na frase de abertura, que não é normativa. Assim, alguém pode argumentar que um glossário sem ligações continua sendo um dicionário, e A3 cairia. O teste fica sem âncora.

**2. V3 depende de algo que o Núcleo não tem.**
"Um id que existia na versão anterior sumiu" pressupõe uma versão anterior guardada. Mas o histórico é o módulo M-HIS, e um dicionário do perfil Átomo não tem histórico. A verificação do Núcleo depende de um módulo.

**3. Não está definido quando a coisa descrita continua sendo a mesma.**
A2 diz que o id não muda mesmo que o alvo mude. Mas se `parse()` vira `parseInput()` em outro arquivo, é a mesma coisa renomeada, ou uma remoção seguida de uma criação? Sem dizer quem decide, ferramentas diferentes dão resultados diferentes para o mesmo sistema.

**4. Faltam fusão, divisão e reativação.**
A única saída é "removida". Na prática, duas coisas se fundem, uma se divide em duas, e uma coisa removida volta a existir. Sem um equivalente do redirecionamento da Wikipédia, toda ligação para algo que foi fundido vira um aviso permanente, sem indicar para onde ir.

**5. V6 e V7 se confundem quando o inventário é manual.**
Se o inventário é uma lista escrita à mão, "o alvo existe" acaba significando "o alvo está na lista", e V7 vira o mesmo que V6. Se V7 quer dizer "existe no sistema real", então ela não pode ser verificada só com o arquivo exportado, o que contraria P5. Em qualquer caso, o texto promete mais do que entrega: a completude é relativa ao inventário, e isso não está escrito.

**6. Não está definido como se compara um alvo com um item do inventário.**
V5 e V6 comparam textos. `src/Miniaba.js` e `src/miniaba.js` são iguais? E `src\miniaba.js`? Duas implementações podem dar resultados opostos para o mesmo dicionário.

## Regras que não dá para verificar

**7. "Quem lê só o resumo DEVE entender o que a coisa é".**
É um DEVE que nenhuma máquina confere. V1 só verifica se o campo está vazio. Uma obrigação que não se verifica enfraquece as que se verificam.

**8. O aviso "resumo muito longo" não tem limite.**
Sem número, cada implementação escolhe o seu. Além disso, quem precisa de resumo curto é o marcador "i" (M-GLO), e não o Núcleo.

**9. Princípios e regras se misturam.**
P4 contém um DEVE e P5 um DEVERIA. Então os princípios são, ao mesmo tempo, justificativa e norma, e a regra de justificação ("toda regra cita o princípio que a sustenta") fica circular para eles.

## O que falta

**10. O protocolo não é autossuficiente.**
Ele cita o "prompt-mestre" três vezes: as 11 seções do M-PAG, a regra de manutenção e o perfil Integrado. Quem não tem esse documento não consegue cumprir o M-PAG.

**11. A conformidade só é declarada em texto.**
O verificador não tem como saber, pelo arquivo, quais módulos deve conferir.

**12. Não há esquema da serialização.**
O JSON de referência é mostrado por exemplo, e não definido. Um JSON Schema torna V1 e V2 triviais e dá às implementações uma referência exata. A própria governança da 0.1 exige "conjunto de verificações e implementação de referência" a cada versão publicada, e a 0.1 não traz nenhum dos dois.

**13. Não há como ligar dicionários diferentes.**
Os ids são únicos só dentro de um Dicionário, mas o M-MIN já sugere ligação com outro protocolo. Falta sintaxe e regra para referências externas.

**14. Ids criados em paralelo podem colidir.**
O exemplo usa ids de 5 caracteres (`k7f2q`). Com várias pessoas ou ferramentas criando entradas ao mesmo tempo, sem um gerador central, a colisão passa a ser provável quando o dicionário cresce. Também não há caracteres reservados, então um id com `|` ou `]` quebra a sintaxe de ligação.

**15. Só um idioma.**
P3 diz que o protocolo não impõe idioma, mas `nome` e `resumo` só aceitam um.

**16. Não há regras de conflito entre módulos.**
Se dois módulos definem o mesmo campo, qual vale? Como um módulo declara as suas dependências?

## Três observações de alinhamento com a prática atual

**17. O prefixo `x-` foi abandonado pela IETF em 2012** (RFC 6648). Extensões que dão certo viram padrão e ficam presas ao prefixo para sempre (o caso clássico é `X-Forwarded-For`). Nomes qualificados por dono evitam o problema.

**18. O nome "Tolerância" (P4) lembra a lei de Postel**, que hoje é vista com desconfiança (RFC 9413), porque aceitar entradas malformadas cria ecossistemas frágeis. O que P4 define é mais estreito e mais seguro: preservar dados bem formados que não se entende. O nome deveria dizer isso.

**19. V7 depende do sistema concreto**, e não só do Dicionário. É a única verificação que não pode ser feita olhando apenas o arquivo. Isso toca em P5: ler o Dicionário sem a aplicação é possível, mas verificá-lo por inteiro não é. (Ligado ao ponto 5.)

## O que não precisa mudar

O lema, os cinco princípios, os quatro axiomas, a estrutura de módulos e perfis e a governança estão certos e foram mantidos. A 0.2 não muda a ideia do protocolo: leva as regras dele até o fim.
