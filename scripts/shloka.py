"""Put today's Bhagavad Gita shloka into README.md, between the SHLOKA markers.

Runs daily from .github/workflows/shloka.yml. Picks a verse by the day of the
year, so it changes every day and repeats after the list ends.
"""
import datetime
import re
from pathlib import Path

SHLOKAS = [
    ("2.47", "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन।\nमा कर्मफलहेतुर्भूर्मा ते सङ्गोऽस्त्वकर्मणि॥",
     "Your right is to the work alone, never to its fruits. Don't work for the reward, and don't fall into doing nothing."),
    ("4.7", "यदा यदा हि धर्मस्य ग्लानिर्भवति भारत।\nअभ्युत्थानमधर्मस्य तदात्मानं सृजाम्यहम्॥",
     "Whenever righteousness declines and wrongdoing rises, I manifest Myself."),
    ("4.8", "परित्राणाय साधूनां विनाशाय च दुष्कृताम्।\nधर्मसंस्थापनार्थाय सम्भवामि युगे युगे॥",
     "To protect the good, end the wicked and re-establish dharma, I appear age after age."),
    ("18.66", "सर्वधर्मान्परित्यज्य मामेकं शरणं व्रज।\nअहं त्वा सर्वपापेभ्यो मोक्षयिष्यामि मा शुचः॥",
     "Let go of everything else and take refuge in Me alone. I will free you from all sins; do not grieve."),
    ("9.22", "अनन्याश्चिन्तयन्तो मां ये जनाः पर्युपासते।\nतेषां नित्याभियुक्तानां योगक्षेमं वहाम्यहम्॥",
     "For those who worship Me with undivided devotion, I bring what they lack and protect what they have."),
    ("9.26", "पत्रं पुष्पं फलं तोयं यो मे भक्त्या प्रयच्छति।\nतदहं भक्त्युपहृतमश्नामि प्रयतात्मनः॥",
     "A leaf, a flower, a fruit or a little water, offered with love, I gladly accept."),
    ("9.34", "मन्मना भव मद्भक्तो मद्याजी मां नमस्कुरु।\nमामेवैष्यसि युक्त्वैवमात्मानं मत्परायणः॥",
     "Fix your mind on Me, be devoted to Me, worship Me and bow to Me; absorbed in Me, you will surely come to Me."),
    ("18.65", "मन्मना भव मद्भक्तो मद्याजी मां नमस्कुरु।\nमामेवैष्यसि सत्यं ते प्रतिजाने प्रियोऽसि मे॥",
     "Think of Me, be devoted to Me, offer to Me, bow to Me. You will come to Me; I promise, for you are dear to Me."),
    ("2.20", "न जायते म्रियते वा कदाचि-\nन्नायं भूत्वा भविता वा न भूयः।\nअजो नित्यः शाश्वतोऽयं पुराणो\nन हन्यते हन्यमाने शरीरे॥",
     "The soul is never born and never dies. Unborn, eternal and ancient, it is not destroyed when the body is."),
    ("2.22", "वासांसि जीर्णानि यथा विहाय\nनवानि गृह्णाति नरोऽपराणि।\nतथा शरीराणि विहाय जीर्णा-\nन्यन्यानि संयाति नवानि देही॥",
     "Just as we discard worn-out clothes for new ones, the soul leaves worn-out bodies for new ones."),
    ("2.23", "नैनं छिन्दन्ति शस्त्राणि नैनं दहति पावकः।\nन चैनं क्लेदयन्त्यापो न शोषयति मारुतः॥",
     "Weapons cannot cut the soul, fire cannot burn it, water cannot wet it, and wind cannot dry it."),
    ("2.14", "मात्रास्पर्शास्तु कौन्तेय शीतोष्णसुखदुःखदाः।\nआगमापायिनोऽनित्यास्तांस्तितिक्षस्व भारत॥",
     "Heat and cold, joy and sorrow come and go like the seasons. They are temporary; learn to bear them calmly."),
    ("2.48", "योगस्थः कुरु कर्माणि सङ्गं त्यक्त्वा धनञ्जय।\nसिद्ध्यसिद्ध्योः समो भूत्वा समत्वं योग उच्यते॥",
     "Do your work steady in yoga, free of attachment, equal in success and failure. That evenness is yoga."),
    ("2.50", "बुद्धियुक्तो जहातीह उभे सुकृतदुष्कृते।\nतस्माद्योगाय युज्यस्व योगः कर्मसु कौशलम्॥",
     "Commit yourself to yoga, for yoga is skill in action."),
    ("3.21", "यद्यदाचरति श्रेष्ठस्तत्तदेवेतरो जनः।\nस यत्प्रमाणं कुरुते लोकस्तदनुवर्तते॥",
     "Whatever a great person does, others follow. The standard they set, the world takes up."),
    ("3.35", "श्रेयान्स्वधर्मो विगुणः परधर्मात्स्वनुष्ठितात्।\nस्वधर्मे निधनं श्रेयः परधर्मो भयावहः॥",
     "Better your own path done imperfectly than someone else's path done perfectly."),
    ("4.38", "न हि ज्ञानेन सदृशं पवित्रमिह विद्यते।\nतत्स्वयं योगसंसिद्धः कालेनात्मनि विन्दति॥",
     "Nothing in this world purifies like knowledge. One perfected in yoga finds it within, in time."),
    ("4.39", "श्रद्धावाँल्लभते ज्ञानं तत्परः संयतेन्द्रियः।\nज्ञानं लब्ध्वा परां शान्तिमचिरेणाधिगच्छति॥",
     "One with faith, dedication and self-control gains knowledge, and with it soon finds supreme peace."),
    ("6.5", "उद्धरेदात्मनात्मानं नात्मानमवसादयेत्।\nआत्मैव ह्यात्मनो बन्धुरात्मैव रिपुरात्मनः॥",
     "Lift yourself up by your own effort and never put yourself down. You are your own best friend, or your own enemy."),
    ("6.17", "युक्ताहारविहारस्य युक्तचेष्टस्य कर्मसु।\nयुक्तस्वप्नावबोधस्य योगो भवति दुःखहा॥",
     "Balance in eating, rest, work, sleep and waking makes yoga a remover of sorrow."),
    ("6.35", "असंशयं महाबाहो मनो दुर्निग्रहं चलम्।\nअभ्यासेन तु कौन्तेय वैराग्येण च गृह्यते॥",
     "The mind is restless and hard to control, no doubt, but practice and detachment can tame it."),
    ("7.7", "मत्तः परतरं नान्यत्किञ्चिदस्ति धनञ्जय।\nमयि सर्वमिदं प्रोतं सूत्रे मणिगणा इव॥",
     "There is nothing higher than Me. Everything rests on Me, like pearls strung on a thread."),
    ("8.7", "तस्मात्सर्वेषु कालेषु मामनुस्मर युध्य च।\nमय्यर्पितमनोबुद्धिर्मामेवैष्यस्यसंशयम्॥",
     "So remember Me at all times and do your duty. With mind and intellect offered to Me, you will surely reach Me."),
    ("10.8", "अहं सर्वस्य प्रभवो मत्तः सर्वं प्रवर्तते।\nइति मत्वा भजन्ते मां बुधा भावसमन्विताः॥",
     "I am the source of all; everything flows from Me. The wise who know this worship Me with love."),
    ("10.10", "तेषां सततयुक्तानां भजतां प्रीतिपूर्वकम्।\nददामि बुद्धियोगं तं येन मामुपयान्ति ते॥",
     "To those always devoted and worshipping Me with love, I give the understanding by which they come to Me."),
    ("10.20", "अहमात्मा गुडाकेश सर्वभूताशयस्थितः।\nअहमादिश्च मध्यं च भूतानामन्त एव च॥",
     "I am the Self seated in the heart of every being; I am their beginning, middle and end."),
    ("12.13", "अद्वेष्टा सर्वभूतानां मैत्रः करुण एव च।\nनिर्ममो निरहङ्कारः समदुःखसुखः क्षमी॥",
     "Dear to Me is one who hates no one, is friendly and kind, free of ego, steady in joy and sorrow, and forgiving."),
    ("15.7", "ममैवांशो जीवलोके जीवभूतः सनातनः।\nमनःषष्ठानीन्द्रियाणि प्रकृतिस्थानि कर्षति॥",
     "Every living soul in this world is an eternal part of Me."),
    ("18.78", "यत्र योगेश्वरः कृष्णो यत्र पार्थो धनुर्धरः।\nतत्र श्रीर्विजयो भूतिर्ध्रुवा नीतिर्मतिर्मम॥",
     "Wherever Krishna and Arjuna are together, there will surely be fortune, victory, prosperity and righteousness."),
]


def block(today):
    ref, verse, meaning = SHLOKAS[today.timetuple().tm_yday % len(SHLOKAS)]
    verse_lines = "<br/>\n".join(verse.split("\n"))
    return f"""<div align="center">

<b>{verse_lines}</b>

<sub>Bhagavad Gita {ref}</sub>

<i>✿ {meaning} ✿</i>

<sub>updated {today.strftime('%d %b %Y')} · a new shloka every day</sub>

</div>"""


def main():
    readme = Path("README.md")
    text = readme.read_text(encoding="utf-8")
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5, minutes=30))).date()
    new = re.sub(r"(<!-- SHLOKA:START -->).*?(<!-- SHLOKA:END -->)",
                 lambda m: f"{m.group(1)}\n{block(today)}\n{m.group(2)}", text, flags=re.S)
    if new != text:
        readme.write_text(new, encoding="utf-8")
        print("README updated")
    else:
        print("no change")


if __name__ == "__main__":
    main()
