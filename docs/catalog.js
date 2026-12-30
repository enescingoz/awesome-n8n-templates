// Leave every export accessible without JavaScript.
(() => {
  const panel = document.getElementById('filter');
  const query = document.getElementById('query');
  const trigger = document.getElementById('trigger');
  const matches = document.getElementById('matches');
  const groups = Array.from(document.querySelectorAll('.list'), section => {
    const topic = section.querySelector('h2')?.textContent || '';
    const link = section.id && document.querySelector('a[href="#' + section.id + '"]');
    const items = Array.from(section.querySelectorAll('article'), article => ({
      article,
      terms: [topic, article.querySelector('h3').textContent,
        article.querySelector('p').textContent, article.querySelector('small').textContent,
        ...Array.from(article.querySelectorAll('details code'), code => code.textContent)].join(' ').toLowerCase(),
      triggers: article.querySelector('small').textContent.split(' · ')[0].split(' / ')
    }));
    return {section, link, items};
  });

  function filter() {
    const words = query.value.trim().toLowerCase().split(/\s+/);
    let total = 0;
    for (const {section, link, items} of groups) {
      let count = 0;
      for (const {article, terms, triggers} of items) {
        const show = (!trigger.value || triggers.includes(trigger.value)) &&
          words.every(word => terms.includes(word));
        article.hidden = !show;
        if (show) count++;
      }
      section.hidden = !count;
      if (link) {
        link.hidden = !count;
        link.textContent = link.textContent.replace(/\(\d+\)$/, '(' + count + ')');
      }
      total += count;
    }
    matches.textContent = total ? total + (total === 1 ? ' workflow' : ' workflows') :
      'No matches. Try a shorter search or clear the trigger.';
  }

  query.addEventListener('input', filter);
  trigger.addEventListener('change', filter);
  panel.hidden = false;
  filter();
})();
