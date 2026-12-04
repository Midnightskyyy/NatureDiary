for (const box of document.querySelectorAll('[data-multiselect]')) {
    const search = box.querySelector('[type=search]');
    const labels = [...box.querySelectorAll('label')];
    function refresh() {
        const query = search.value.trim().toLocaleLowerCase('ru');
        for (const label of labels) label.parentElement.hidden = !label.textContent.toLocaleLowerCase('ru').includes(query);
        box.querySelector('small').hidden = labels.some(label => !label.parentElement.hidden);
        box.querySelector('summary span').textContent = 'выбрано ' + box.querySelectorAll(':checked').length;
    }
    search.addEventListener('input', refresh);
    box.addEventListener('change', event => {
        refresh();
        if (event.target.type === 'checkbox') {
            box.closest('form[data-auto-filter]')?.requestSubmit();
        }
    });
    refresh();
}
