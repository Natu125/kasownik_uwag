// Rozszerzamy obszar kliknięcia; zwykły link nadal działa z klawiatury.
(() => {
    const tabela = document.querySelector("#result_list");
    if (!tabela) return;

    tabela.querySelectorAll("tbody tr").forEach((wiersz) => {
        if (wiersz.querySelector(".field-podglad_zgloszenia a")) {
            wiersz.classList.add("wiersz-zgloszenia");
        }
    });

    tabela.addEventListener("click", (zdarzenie) => {
        if (zdarzenie.defaultPrevented || zdarzenie.button !== 0) return;
        if (zdarzenie.ctrlKey || zdarzenie.metaKey || zdarzenie.shiftKey || zdarzenie.altKey) return;
        const element = zdarzenie.target;
        if (!(element instanceof Element)) return;
        // Checkbox i cała jego komórka służą wyłącznie do zaznaczania spraw.
        if (element.closest("a, button, input, select, textarea, label, [contenteditable], .action-checkbox")) return;
        if (window.getSelection()?.toString()) return;

        const wiersz = element.closest("tbody tr");
        const link = wiersz?.querySelector(".field-podglad_zgloszenia a");
        if (link) window.location.assign(link.href);
    });
})();
