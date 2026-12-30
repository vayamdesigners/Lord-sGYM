"""The small "read this next" card (shown by js/site.js).

For each page: up to three suggestions, best first. The visitor sees one of them, the first whose page they have
not opened yet. Only pages that already exist here.   (page, the question, where it leads, picture)
On Wellness the suggestion follows the condition they picked: the fifth value is that tab's name."""
from articles import A

FOOD = ('plan.html#food', 'What should you eat with it?', 'Tap the thali', 'a-lunch')
SEE = ('visit.html', 'Want to see the floor first?', 'Plan a visit', 'gym-turf')
WHOLE = ('lifestyle.html', 'You train for one hour. What about the other 23?', 'Lifestyle', 'day-bed')
PROOF = ('results.html', 'Does it work for ordinary people?', 'Members, before and after', 't3-after')

TIPS = {
 'index': [('wellness.html', 'Did your doctor say diabetes, thyroid or BP?', 'See which muscles come first', 'body-sugar'), WHOLE, ('why-lords-gym.html', 'Comparing gyms?', 'Five questions to ask any of them', 'plate-s')],
 'wellness': [('learn/exercise-for-type-2-diabetes.html', 'Diabetes: which exercises help?', 'Exercise and type 2 diabetes', 'body-sugar', 'sugar'),
              ('learn/weight-loss-with-hypothyroidism.html', 'Thyroid: why is the weight stuck?', 'Weight loss with hypothyroidism', 'body-thyroid', 'thyroid'),
              ('learn/weight-loss-not-happening.html', 'Eating less, and the scale will not move?', 'Why weight loss stalls', 'body-weight', 'weight'),
              ('learn/exercise-with-high-blood-pressure.html', 'High BP: which exercises are safe?', 'Exercise and blood pressure', 'body-bp', 'bp'),
              ('learn/exercise-for-pcos.html', 'PCOS: where do you start?', 'Exercise for PCOS', 'body-pcos', 'pcos'),
              ('learn/exercise-for-fatty-liver.html', 'Fatty liver: what helps?', 'Exercise for fatty liver', 'body-liver', 'liver'),
              ('learn/strength-training-after-40.html', 'Is it too late to start lifting?', 'Strength training after 40', 'body-menopause', 'menopause'),
              ('learn/why-muscle-mass-matters-with-age.html', 'Why does muscle matter so much?', 'Muscle and age', 'body-muscle', 'muscle'), FOOD],
 'lifestyle': [FOOD, ('training.html', 'Ready for your one hour?', 'See the training', 'a-grip'), ('learn/sleep-and-weight-management.html', 'Is bad sleep adding weight?', 'Sleep and weight', 'day-bed')],
 'training': [FOOD, WHOLE, PROOF],
 'plan': [('training.html', 'Food sorted. What about the lifting?', 'See the training', 'a-grip'), ('nutrition-coaching.html', 'Want help with your own kitchen?', 'Nutrition guidance', 'a-rice'), PROOF],
 'knowledge-hub': [('wellness.html', 'Reading about a health problem?', 'See which muscles come first', 'body-sugar'), WHOLE, FOOD],
 'results': [('training.html', 'How did they train?', 'See the training', 'a-grip'), FOOD, SEE],
 'visit': [('faq.html', 'Fees, timings, women, beginners?', 'Questions and answers', 'hub-s'), PROOF],
 'why-lords-gym': [PROOF, SEE],
 'faq': [SEE, PROOF],
 # service pages
 'personal-training': [FOOD, PROOF], 'gym-membership': [SEE, ('personal-training.html', 'Not sure of your form?', 'Personal training', 'a-rack')],
 'weight-management': [FOOD, ('learn/weight-loss-not-happening.html', 'Eating less, and the scale will not move?', 'Why weight loss stalls', 'a-tape'), PROOF],
 'strength-training': [('learn/protein-sources-in-indian-food.html', 'Lifting? Where is your protein?', 'Protein in Indian food', 'a-dal'), WHOLE],
 'nutrition-coaching': [FOOD, ('training.html', 'Food sorted. What about the lifting?', 'See the training', 'a-grip')],
 'womens-health': [('wellness.html#pcos', 'PCOS on your report?', 'See which muscles come first', 'body-pcos'), ('learn/strength-training-for-women.html', 'Will lifting make you bulky?', 'Strength training for women', 'a-woodbell')],
 'beginner-fitness': [('learn/how-to-start-going-to-the-gym.html', 'First day nerves?', 'How to start going to the gym', 'a-treadmill'), SEE],
 'programmes': [PROOF, FOOD],
}
# articles: health ones lead to the same condition on Wellness, the rest to the page that acts on them
HEALTH = {'exercise-for-type-2-diabetes': 'sugar', 'weight-loss-with-hypothyroidism': 'thyroid', 'exercise-with-high-blood-pressure': 'bp', 'exercise-for-pcos': 'pcos', 'exercise-for-fatty-liver': 'liver'}
GROUP = {'food': [FOOD, ('nutrition-coaching.html', 'Want help with your own kitchen?', 'Nutrition guidance', 'a-rice')], 'weight': [('weight-management.html', 'Want a plan, not another article?', 'Weight management', 'a-tape'), FOOD],
         'strength': [('strength-training.html', 'Want someone to check your form?', 'Strength training', 'a-rack'), FOOD], 'beginner': [('beginner-fitness.html', 'Never been to a gym?', 'Starting from zero', 'a-kettle'), SEE],
         'recovery': [WHOLE, FOOD], 'health': [('wellness.html', 'Which muscles would we start with?', 'Wellness', 'body-weight'), FOOD]}
for _a in A:
    k = HEALTH.get(_a['slug'])
    TIPS['learn/' + _a['slug']] = ([('wellness.html#' + k, 'Which muscles would we start with?', 'See them on the figure', 'body-' + k)] if k else []) + GROUP[_a['g']]


def tips(name):
    rows = TIPS.get(name)
    if not rows: return ''
    def row(u, ask, where, pic, when=''):
        kind = 'jpg' if pic.startswith('t3') else 'webp'; cls = ' class="cut"' if pic.startswith(('fig', 'plate', 'hub')) else ''
        return f'<a href="{u}"{f" data-when={chr(34)}{when}{chr(34)}" if when else ""} hidden><img{cls} src="img/{pic}.{kind}" alt="" width="84" height="84" loading="lazy"><span><b>{ask}</b> <small>{where}</small></span></a>'
    return ('<aside class="tip" data-field="frame" aria-label="Suggestion" hidden>' + ''.join(row(*r) for r in rows)
            + '<button type="button" class="tip-x" aria-label="Close this suggestion"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 5l14 14M19 5 5 19" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"/></svg></button></aside>\n')
