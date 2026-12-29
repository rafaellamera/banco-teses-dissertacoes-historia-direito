# ui.R

ui <- page_fluid(
  theme = bs_theme(version = 5),
  title = "Banco de Teses e Dissertações - História do Direito",
  padding = 0,

  tags$head(
    tags$link(rel = "stylesheet", href = "styles.css"),
    if (nzchar(goatcounter_codigo)) tagList(
      tags$script(
        `data-goatcounter` = sprintf("https://%s.goatcounter.com/count", goatcounter_codigo),
        async = NA, src = "//gc.zgo.at/count.js"
      ),
      # registra também cada troca de aba como evento ("aba-Buscar", "aba-Gráficos"...)
      tags$script(HTML(
        "document.addEventListener('shown.bs.tab', function (e) {
           if (window.goatcounter && window.goatcounter.count) {
             window.goatcounter.count({path: 'aba-' + e.target.textContent.trim(),
                                       title: e.target.textContent.trim(), event: true});
           }
         });"
      )),
      # contador público de acessos à página inicial do app (some se o GoatCounter não responder)
      tags$script(HTML(sprintf(
        "document.addEventListener('DOMContentLoaded', function () {
           var p = location.pathname.indexOf('/', 1) > 0 ? location.pathname : '/banco-teses-dissertacoes-historia-direito/';
           fetch('https://%s.goatcounter.com/counter/' + encodeURIComponent(p) + '.json')
             .then(function (r) { if (!r.ok) throw r.status; return r.json(); })
             .then(function (d) {
               var n = parseInt(String(d.count).replace(/\\D/g, ''), 10);
               if (isNaN(n)) return;
               n = n + %d;
               document.getElementById('abd-visitas-n').textContent = n.toLocaleString('pt-BR');
               document.getElementById('abd-visitas').hidden = false;
             })
             .catch(function () {});
         });", goatcounter_codigo, goatcounter_base
      )))
    )
  ),

  div(
    class = "abd-shell",

    div(
      class = "abd-masthead",
      span(class = "abd-kicker", "Observatório dos Direitos Sociais do Semiárido · DATALAB-ODSS · PPGD-UFERSA"),
      h1(class = "abd-title", "Banco de Teses e Dissertações em História do Direito"),
      p(class = "abd-subtitle",
        sprintf("1994-2024 · %d registros de mestrado e doutorado em Programas de Pós-Graduação em Direito no Brasil", n_total)),
      p(class = "abd-byline", "Rafael Lamera Giesta Cabral · UFERSA")
    ),

    contribuicao_ui("contribuicao"),

    navset_tab(
      nav_panel("Buscar", busca_ui("busca")),
      nav_panel("Gráficos", graficos_ui("graficos")),
      nav_panel("Rede de Orientação", rede_ui("rede")),
      nav_panel(
        "Sobre a metodologia",
        div(class = "abd-article", includeMarkdown("www/sobre.md"))
      )
    ),

    tags$footer(
      class = "abd-footer",
      p(
        class = "abd-footer-line",
        "Desenvolvido por Rafael Lamera Giesta Cabral · UFERSA · Código aberto · Projeto disponível no ",
        tags$a(
          href = "https://github.com/rafaellamera/banco-teses-dissertacoes-historia-direito",
          target = "_blank", rel = "noopener noreferrer",
          "GitHub"
        )
      ),
      p(
        class = "abd-footer-line",
        "Dados: Banco de Teses e Dissertações da CAPES (1994-2024). Última atualização: 28 de dezembro de 2026."
      ),
      div(
        class = "abd-footer-links",
        tags$a(
          href = "mailto:rafaelcabral@ufersa.edu.br",
          target = "_blank", title = "E-mail",
          icon("envelope")
        ),
        tags$a(
          href = "https://github.com/rafaellamera",
          target = "_blank", rel = "noopener noreferrer", title = "GitHub",
          icon("github")
        ),
        tags$a(
          href = "https://orcid.org/0000-0002-6442-4924",
          target = "_blank", rel = "noopener noreferrer", title = "ORCID",
          icon("id-badge")
        ),
        tags$a(
          href = "http://lattes.cnpq.br/8035594335420500",
          target = "_blank", rel = "noopener noreferrer", title = "Lattes",
          icon("file-lines")
        )
      )
    )
  )
)
