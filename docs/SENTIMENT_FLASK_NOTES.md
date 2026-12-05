# Sentiment (Part 1): what to show in the Flask dashboard

Owner: Worakamon. Written 1 Dec 2026 from the full re-run of `analysis/insight.ipynb` (section 7). Numbers are from that run; update them after 7.6e2 is run. Every table named here is saved by cell 7.7 in `outputs/analysis/`.

## 1. Pages and the file behind each

| Page / card | What it shows | File (outputs/analysis) |
|---|---|---|
| Category card (one per category) | Audience feeling, what people love, what they dislike | `category_insights.csv` (`feeling`, `people_love`, `people_dislike`), `category_comment_themes.csv` (`themes`, `tone`, `summary`) |
| "For creators" tab | 3 ideas per category | `category_insights.csv` (`creator_ideas`) |
| "For brands" tab | 3 notes per category | `category_insights.csv` (`brand_notes`) |
| Video list per category | Title, channel, tone, themes, likes, dislikes, one verified quote | `category_video_summaries.csv` (15 videos per category) |
| Top 1 YouTuber card | Tone, themes, 2-3 sentence summary | `top1_channel_summary.csv` |
| Popular videos: negative vs positive | Why a popular video is liked or disliked, `banter` flag | `popular_video_reading.csv` |
| Trending vs Control | Mean sentiment, share negative, 95% interval | `sentiment_trending_vs_control_xlmr(_difference/_by_country).csv`, `sentiment_matched_pairs_trending_vs_control.csv` |
| Real shares positive / neutral / negative | Gemini shares on 500 random comments | `sentiment_gemini_shares_random_sample.csv` |
| Category comparison | Trending vs control per category, stacked shares | `sentiment_trending_vs_control_by_category.csv`, `sentiment_feeling_shares_by_category.csv` |
| Video length | Trending vs control by length, and inside each category | `sentiment_trending_vs_control_by_video_length.csv`, `..._length_by_category.csv` |
| Sentiment vs performance, days on list, rank | Correlations and groups | `sentiment_performance_*.csv`, `sentiment_by_days_on_list.csv`, `sentiment_by_best_rank.csv` |
| What kind of content is trending (new, 7.6e2) | Share of GTA 6, origin (india, korea ...) and kind per category and country, sentiment per label | `sentiment_content_mix_by_category_country.csv`, `sentiment_content_sentiment.csv`, `sentiment_content_topics_by_category.csv`, `video_content_labels.csv` |
| Gaming deep dive (new, 7.6l) | Best vs worst received Gaming videos: features, sentiment per game, what viewers praise and criticise, what makes a Gaming video win (ideas) | `sentiment_gaming_best_vs_worst_features.csv`, `sentiment_gaming_sentiment_by_game.csv`, `gaming_best_vs_worst_reading.csv`, `gaming_winning_factors.csv` |
| Any custom chart | One row per video with sentiment, category, length, views | `sentiment_video_level_*.csv` |

## 2. Rules for the parts that come from Gemini
- Put a **"Gemini API result"** label on every card that comes from Gemini (themes, feeling, likes, dislikes, creator ideas, brand notes, popular-video reading, content labels).
- Say what it is based on: the 50 most liked comments of each of 15 videos per category (7.6i), 150 random comments per category (7.6e), 10 videos per group (7.6k). It is the popular opinion in a sample, not every comment.
- Creator ideas and brand notes are **ideas from the data, not tested advice**.
- Quotes (`quote`) were checked by the code to appear in the comments; show them as examples.
- Content labels (7.6e2) come from the title, channel and category only: a good guess, not a fact.

## 3. Findings to tell (as of 1 Dec run)
1. **Trending is not more negative than control, and is slightly more positive.** XLM-R trending -0.013 vs control -0.065 (difference +0.051, 95% interval 0.019 to 0.081); matched pairs (4,540) +0.12 (0.058 to 0.18), trending more positive in 66% of pairs; VADER difference about 0. Gemini on 500 random comments shows no difference (negative 31.8% in both): say "not more negative, maybe slightly more positive".
2. **The method changes the picture.** Negative share: XLM-R 39.6%, Gemini 31.8%, VADER 26.2%; accuracy against 73 hand labels: VADER 56%, XLM-R 74%, Gemini 81%. Use Gemini for real shares (about 36% positive / 32% neutral / 32% negative) and XLM-R only to compare groups.
3. **Category matters more than trending status.** Music is the most positive (negative about 21%), Gaming the most negative (about 38%). Trending beats control inside Gaming (+0.136), Entertainment (+0.126) and People & Blogs (+0.121); Music shows no clear difference.
4. **Video length:** 1-5 minutes trending is more positive than control (+0.18); longer videos are not clearly different, and control has very few long videos (do not over-read).
5. **Popular "negative" videos are mostly GTA 6 hype.** 7 of the 10 most negative popular videos are GTA 6; Gemini reads them as positive 5 / mixed 5 / negative 0, with `banter` = yes for 9 of 10. The 10 most positive popular videos are all Music (6 Punjabi/Hindi songs). The two groups differ by category, so set `POPULAR_CATEGORY = "Gaming"` in 7.6k for a fair comparison.
6. **No link between sentiment and views** (Spearman 0.003). Better best rank goes with slightly better sentiment (-0.18, partly the Music effect). Days on the list: no clear link.
7. **What people talk about:** Gaming = GTA 6 hype, nostalgia, criticism of the industry and performance; Music = fans streaming together, emotional connection, praise for visuals and vocals; Entertainment = trailers, nostalgia, remake fatigue, "trailer reveals too much".
8. **Ideas for creators and brands:** Gaming: long live events, consistent uploads, no forced scripts. Music: cinematic visuals, callbacks to earlier work, authenticity, good mastering. Entertainment: tease rather than reveal, honour the lore, avoid clickbait and ragebait.
9. **What kind of content is trending (7.6e2, all 4,606 trending videos labelled by Gemini from the title).**
   - **GTA 6 is 24% of all trending videos** (Gaming 29%, People & Blogs 22%, Entertainment 18%; by country US 24.5%, CA 24.7%, GB 27.6%, AU 28.2%). 56% of all trending videos are gameplay or streams (Gaming 80%).
   - **Content is mostly Western** (90% of all videos). Music is 55% Western, 15% Latin, 13% Indian (Punjabi and Hindi), 12% other, 3% Korean. India is 7% of Entertainment and 10% of Film & Animation; the Avengers: Doomsday trailers alone are 70 Entertainment and 39 Film & Animation videos.
   - **GTA 6 videos score more negative with XLM-R** (mean -0.106 vs +0.020 for other videos; negative 41% vs 33%; inside Gaming -0.091 vs -0.036), but 7.6k shows much of it is hype and slang, so do not read it as unhappy viewers.
   - **By kind:** music videos are the most positive (+0.31), news or commentary the most negative (-0.16, 184 videos), trailers about neutral (+0.03).
   - Non-Western origins have few scored videos (India 30, the rest under 15): `enough_videos` is False except India, so do not compare Korea, Japan, Latin or Arabic.
10. **Gaming deep dive (7.6l, 797 scored Gaming videos; top and bottom quarter = 200 videos each).**
   - **Most positive vs least positive quarter:** GTA 6 is 23% vs 33%; gameplay or stream 86% vs 71%; news or commentary 9% vs 25%; median length 28 vs 25 minutes; median engagement rate 3.2% vs 2.5%; the most positive group has fewer views (172k vs 217k).
   - **Engagement:** the 199 videos with the highest engagement rate are only 12% GTA 6, the lowest 49%: GTA 6 videos get huge views but weaker engagement (median views 177k vs 456k).
   - **By game:** GTA 6 -0.091 (228 videos, 40% negative), Roblox +0.036 (69, 26% negative), Minecraft -0.047 (59). Games with under 30 videos (Pokemon, GTA 5, League of Legends, World of Warcraft) are hints only.
   - **Gemini reading of the 10 most viewed videos of each group:** most positive group: 10 positive; least positive group: 6 positive, 4 mixed, none negative. So the XLM-R "negative" Gaming videos are mostly not unhappy; the mixed ones complain about the streamer's skill or commentary, chat spam, a 30 FPS cap or frame drops, and muted licensed music.
   - **Well received (Gemini, ideas):** a genuine personality, long-form uncut sessions, a community feel, few ads. **Poorly received:** distracting commentary, weak play, spam in the chat, technical performance. Creator ideas: clean playthroughs with little commentary, pinned timestamps and a calm chat, authentic long-form over performative energy.
   - **Caution:** both reading groups are mostly GTA 6 streams in the launch window, so this is what was well received now. The `banter` flag was "yes" for 19 of 20 videos, so it does not separate the groups: do not use it as evidence.

## 4. Caveats to show on the page
- About 16 days of data (control 5 days) and 10 random comments per video; associations, not causes.
- The window is the GTA 6 launch: about a quarter of all trending videos are about it (finding 9).
- Content labels come from titles only (Gemini); the origin is the origin of the content, not of the viewers.
- Groups with fewer than 30 videos (`enough_videos` = False) are hints only; Australia and US control groups are 18-19 videos.
- XLM-R leans negative and is weaker on slang and jokes.
