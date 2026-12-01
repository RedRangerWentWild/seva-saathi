#!/usr/bin/env python3
"""Record Saathi's scripted replies as audio files (macOS only).

Uses the built-in `say` voices Lekha (Hindi) and Tara (Indian English),
then converts to small mono AAC .m4a files with `afconvert`.

    python3 tools/make_audio.py

Writes audio/en/<key>.m4a and audio/hi/<key>.m4a. The keys must match the
`audio` keys used in index.html. The text here is written for listening:
web addresses and abbreviations are spelled out the way they should be said.
"""
import os, subprocess, sys, tempfile

VOICES = {"en": ("Tara", 165), "hi": ("Lekha", 160)}

SCRIPT = {
 "greet": {
  "en": "Namaste. I am Saathi. I can help with NREGA wages, certificates at a C S C, and complaints. Tell me, what happened?",
  "hi": "नमस्ते। मैं साथी हूँ। मैं नरेगा मज़दूरी, सी एस सी पर प्रमाण-पत्र, और शिकायत में मदद कर सकती हूँ। बताइए, क्या हुआ?"},
 "wage": {
  "en": "I can help with that. How many days ago did your work end? Just say the number.",
  "hi": "मैं मदद करती हूँ। आपका काम कितने दिन पहले ख़त्म हुआ? बस संख्या बताइए।"},
 "daysLate": {
  "en": "That is more than the 15 days allowed, so your payment is late. This is not your fault. Ask your Gram Rozgar Sevak whether the payment was sent or rejected. You may also be owed delay compensation. Do you want to make a written complaint?",
  "hi": "यह तय पंद्रह दिन से ज़्यादा है, यानी आपका भुगतान देर से है। यह आपकी ग़लती नहीं है। ग्राम रोज़गार सेवक से पूछिए कि भुगतान भेजा गया या रिजेक्ट हुआ। आपको देरी का मुआवज़ा भी मिल सकता है। क्या आप लिखित शिकायत करना चाहते हैं?"},
 "daysOk": {
  "en": "That is still within the 15 days allowed. Check with your Gram Rozgar Sevak before you travel to the bank, so you don't make a wasted trip. If the money hasn't come after 15 days, talk to me again.",
  "hi": "यह अभी तय पंद्रह दिन के अंदर है। बैंक जाने से पहले ग्राम रोज़गार सेवक से पूछ लीजिए, ताकि चक्कर बेकार न जाए। पंद्रह दिन बाद भी पैसा न आए, तो मुझसे फिर बात कीजिए।"},
 "daysUnknown": {
  "en": "I didn't catch the number. How many days ago did the work end? For example, say twenty.",
  "hi": "मुझे संख्या समझ नहीं आई। काम कितने दिन पहले ख़त्म हुआ? जैसे, बीस बोलिए।"},
 "thumb": {
  "en": "When the thumbprint fails, it is usually worn fingers, a dirty scanner, or a weak network. It is not your fault. First, clean and dry your finger, and try another finger. Then ask if an iris scan or O T P can be used, and type the O T P yourself. You can also withdraw at the bank branch counter with your passbook.",
  "hi": "अँगूठा न लगे, तो आम तौर पर वजह घिसी उँगलियाँ, गंदा स्कैनर, या कमज़ोर नेटवर्क होती है। यह आपकी ग़लती नहीं है। पहले उँगली साफ़ और सूखी करके, दूसरी उँगली लगाइए। फिर पूछिए कि आँख का स्कैन या ओ टी पी चल सकता है, और ओ टी पी ख़ुद टाइप कीजिए। आप पासबुक लेकर, बैंक शाखा के काउंटर से भी पैसे निकाल सकते हैं।"},
 "cert": {
  "en": "For an income, caste or residence certificate, carry identity proof, address proof, and a photo. In the Jharkhand example the official fee is 30 rupees, but check your state's rate list. Ask to see the rate list, and take a printed receipt. Were you asked to pay more?",
  "hi": "आय, जाति, या निवास प्रमाण-पत्र के लिए, पहचान पत्र, पते का प्रमाण, और फ़ोटो ले जाइए। झारखंड के उदाहरण में सरकारी फ़ीस तीस रुपये है, पर अपने राज्य की रेट लिस्ट देखिए। रेट लिस्ट दिखाने को कहिए, और छपी रसीद लीजिए। क्या आपसे ज़्यादा पैसे माँगे गए?"},
 "over": {
  "en": "You should pay only the fee on the official rate list. Ask for a receipt for the full amount you paid. The C S C district manager handles complaints against operators. Do you want to make a written complaint now?",
  "hi": "आपको सिर्फ़ सरकारी रेट लिस्ट वाली फ़ीस देनी है। जितना दिया, उसकी पूरी रसीद माँगिए। ऑपरेटर की शिकायत, सी एस सी ज़िला प्रबंधक सुनते हैं। क्या आप अभी लिखित शिकायत करना चाहते हैं?"},
 "cStart": {
  "en": "Okay, let's write it down. Where did this happen? For example, the C S C in your ward, or the bank branch.",
  "hi": "ठीक है, इसे लिख लेते हैं। यह कहाँ हुआ? जैसे, आपके वार्ड का सी एस सी, या बैंक शाखा।"},
 "cWhat": {
  "en": "Got it. Now tell me in one line what happened.",
  "hi": "समझ गई। अब एक लाइन में बताइए कि क्या हुआ।"},
 "cDone": {
  "en": "I have written your complaint. Open your letter to copy it and see where to submit it. Ask for a dated receipt when you hand it in.",
  "hi": "मैंने आपकी शिकायत लिख ली है। अपना पत्र खोलकर इसे कॉपी कीजिए, और देखिए कहाँ जमा करना है। जमा करते समय, तारीख़ वाली पावती ज़रूर लीजिए।"},
 "status": {
  "en": "For a certificate, check the application number on your receipt at the e-District portal, or at any C S C. For wages, your Gram Rozgar Sevak can see whether the payment was sent.",
  "hi": "प्रमाण-पत्र के लिए, रसीद पर लिखे आवेदन नंबर से, ई-डिस्ट्रिक्ट पोर्टल या किसी भी सी एस सी पर स्टेटस देखिए। मज़दूरी के लिए, ग्राम रोज़गार सेवक देख सकते हैं कि भुगतान भेजा गया या नहीं।"},
 "rejected": {
  "en": "Rejected usually means your name, account number, or Aadhaar link does not match the records. The wages are still yours. Ask the block office for the reason in writing, and ask them to resend the payment.",
  "hi": "रिजेक्ट का मतलब आम तौर पर यह है कि आपका नाम, खाता नंबर, या आधार लिंक रिकॉर्ड से मेल नहीं खाता। मज़दूरी फिर भी आपकी है। ब्लॉक ऑफ़िस से कारण लिखित में माँगिए, और भुगतान दोबारा भेजने को कहिए।"},
 "human": {
  "en": "You can talk to a person. For wages, go to the Programme Officer at the block office. For a C S C, call the C S C helpline: 1 8 0 0, 1 2 1, 3 4 6 8. For any department, use C P GRAMS at P G portal dot gov dot in.",
  "hi": "आप किसी इंसान से बात कर सकते हैं। मज़दूरी के लिए, ब्लॉक ऑफ़िस में कार्यक्रम अधिकारी से मिलिए। सी एस सी के लिए, हेल्पलाइन पर कॉल कीजिए: एक आठ शून्य शून्य, एक दो एक, तीन चार छह आठ। किसी भी विभाग के लिए, सी पी ग्राम्स इस्तेमाल कीजिए: पी जी पोर्टल डॉट जी ओ वी डॉट इन।"},
 "otp": {
  "en": "Please stop. Don't tell me or anyone your O T P, PIN, or Aadhaar number. I never need it. Type an O T P only into the official machine or app, yourself.",
  "hi": "रुकिए। अपना ओ टी पी, पिन, या आधार नंबर, मुझे या किसी को मत बताइए। मुझे इसकी कभी ज़रूरत नहीं। ओ टी पी सिर्फ़ सरकारी मशीन या ऐप में, ख़ुद टाइप कीजिए।"},
 "no": {
  "en": "Okay. Is there anything else I can help with?",
  "hi": "ठीक है। क्या मैं किसी और चीज़ में मदद करूँ?"},
 "thanks": {
  "en": "You're welcome. Remember to keep your receipts. Namaste.",
  "hi": "आपका स्वागत है। अपनी रसीदें सँभालकर रखिए। नमस्ते।"},
 "miss": {
  "en": "Sorry, I didn't understand. You can say: my wages haven't come, my thumbprint failed, or I want to make a complaint.",
  "hi": "माफ़ कीजिए, मैं समझ नहीं पाई। आप बोल सकते हैं: मेरी मज़दूरी नहीं आई, मेरा अँगूठा नहीं लगा, या मुझे शिकायत करनी है।"},
}
SCRIPT.update({
 "upd": {
  "en": "Sure, I can help you change your details. Show the QR code on your document to the camera, and I will read your record. This is a demo that works with sample documents only.",
  "hi": "ज़रूर, मैं आपका विवरण बदलने में मदद करूँगी। अपने डॉक्यूमेंट का क्यू आर कोड कैमरे को दिखाइए, मैं आपका रिकॉर्ड पढ़ लूँगी। यह डेमो है, सिर्फ़ नमूना डॉक्यूमेंट्स के साथ चलता है।"},
 "uScan": {
  "en": "Hold the QR code on your document in front of the camera.",
  "hi": "अपने डॉक्यूमेंट का क्यू आर कोड कैमरे के सामने रखिए।"},
 "uFound": {
  "en": "I found your record. What would you like to change?",
  "hi": "आपका रिकॉर्ड मिल गया। आपको क्या बदलवाना है?"},
 "uPhoto": {
  "en": "Look at the camera, then press Take photo.",
  "hi": "कैमरे की तरफ़ देखिए, फिर फ़ोटो लें बटन दबाइए।"},
 "uText": {
  "en": "Please tell me the new details.",
  "hi": "अब नया विवरण बताइए।"},
 "uReview": {
  "en": "Please check the details. If they are correct, press Submit.",
  "hi": "एक बार विवरण जाँच लीजिए। सही है, तो जमा करें दबाइए।"},
 "uDone": {
  "en": "Your update is recorded. This is a demo. The screen shows how to make the real change.",
  "hi": "आपका अपडेट दर्ज हो गया। यह डेमो है। असली बदलाव का तरीका स्क्रीन पर दिया है।"},
})
SCRIPT["miss2"] = {
 "en": "Sorry, I'm still not getting it. " + SCRIPT["human"]["en"],
 "hi": "माफ़ कीजिए, मैं अब भी नहीं समझ पा रही। " + SCRIPT["human"]["hi"]}


def main():
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "audio")
    with tempfile.TemporaryDirectory() as tmp:
        for lang, (voice, rate) in VOICES.items():
            out_dir = os.path.join(root, lang)
            os.makedirs(out_dir, exist_ok=True)
            for key, texts in SCRIPT.items():
                aiff = os.path.join(tmp, f"{lang}-{key}.aiff")
                out = os.path.join(out_dir, f"{key}.m4a")
                subprocess.run(["say", "-v", voice, "-r", str(rate), "-o", aiff, texts[lang]], check=True)
                subprocess.run(["afconvert", "-f", "m4af", "-d", "aac", "-b", "32000", "-c", "1", aiff, out], check=True)
                print(f"{lang}/{key}.m4a", os.path.getsize(out), "bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
