# The questions, word for word

Send these as written (translate if the person writes in another language). Skip any question that memory or the chat already answered, and say which answers you reused, like "I'll keep the sound, like last time." If every question in a round is already answered, or they said "defaults", skip that round's message.

## Round 1: right after /make-vlog (one message)

> Let's make your vlog! A few quick questions first. Reply with numbers and letters, like "1a 2b 3a", or just say "defaults".
>
> 1. **Where are your videos?**
>    a) I'll send them here in the chat *(default)*
>    b) A shared Google Photos album or Google Drive link
>    c) They're already in this chat
> 2. **What kind of video?**
>    a) Trip highlights *(default)*
>    b) One day or outing
>    c) Everyday moments
>    d) A special day, like a birthday or holiday
>    e) Something else (tell me)
> 3. **Who will see it?**
>    a) Friends and family, so faces are fine *(default)*
>    b) A public account, so I'll hide the kids' faces (backs of heads, hands, scenery)
> 4. **How long?**
>    a) About 30 seconds
>    b) About 60 seconds
>    c) You pick *(default: about 30 for a day, 60 for a trip)*
> 5. **The sound from your clips?**
>    a) Keep it *(default)*
>    b) Mute it, because I'll add a song in the app
> 6. **Anything I should know?** Who's who, anyone to leave out, or moments you love.
>
> **Here's how it works:**
> 1. I watch every clip and pick the best moments.
> 2. I show you a storyboard: one picture per shot with its text, plus the first 4 seconds as a quick low-quality video.
> 3. You tell me what to change, and I update it until you're happy.
> 4. Once you approve, I make the full video in high quality, ready to download and post. I never post anything for you.

If they picked 1a, follow with only their phone's steps from `getting-clips-in.md` in the same message (ask "Android or iPhone?" only if you can't tell).

## Round 2: after you've watched the clips (one message, two pictures)

Make the pictures first: `python3 scripts/style_samples.py <their best clip> <work>/samples --title "<suggested title>"`. Attach `looks.jpg` and `openers.jpg`.

> Here's your footage in a few styles, using one of your own clips.
>
> 7. **Color** (first picture): 1 Natural, 2 A touch warmer *(default)*, 3 Warm film, 4 No change
> 8. **Opening** (second picture): 1 Title over your best moment *(default)*, 2 70s retro title, 3 Text-message chat, 4 Typed "POV" line
> 9. **Title words:** I'd suggest "<your suggestion>". Want something else? (For the chat or POV opening, I'll write the messages and you can change them.)
> 10. **Extras, all optional:** soft sound effects under the opening, hand-drawn doodles (stars, hearts, a "whoa!") on a few moments, a split-screen collage for wide clips, or slow motion on one moment. *(Default: sound effects only if you picked the chat or POV opening.)*

Then build the plan and go straight to the storyboard.

## After the storyboard

> Here's the storyboard and the first 4 seconds. <one line on length and anything unsure>
> Tell me what to change, or say "looks good" and I'll make the full video in high quality.

If they ask, or the storyboard changed a lot since the last round, offer once: "Want a quick low-quality version of the whole video first? It takes a minute and can catch timing issues before the final."

## After the final

> Your video is ready: <length>, <size> MB. Download it and post it from your phone.
>
> Two caption ideas, if you'd like them:
> 1. <caption>
> 2. <caption>

Captions follow `hooks-and-engagement.md`: the feeling in the first line, no kids' names or home details on public accounts.
