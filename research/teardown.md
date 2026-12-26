# noon app teardown (Android, 26 Dec 2026)

App: `com.noon.buyerapp`, version V5.261222.25220 (shown on the Account screen). It was a fresh launch on Aditya's phone. I picked
the UAE store, noon's main market in RESEARCH.md, and skipped the delivery-location step. No other noon-group app (Namshi etc.) is installed,
so there are no companion-app funnels.

**Login:** I tried Aditya's number with +91. noon answered "Logging in with phone number is not available. Please use your
email address to log in." The rules don't allow typing an email, so the whole walk was done **logged out**. That means the screens
that need an order (Orders, Returns, "Track Refund", live return status) could not be seen. Everything below about returns comes
from the screens a customer can reach before or around an order: the product page's returns badge, the Return Policy, and the help
centre.

Taps are counted from the previous step's screen. Seconds are my estimates for a first-time customer who reads the screen.

## Features found

- **Launch:** country picker on a map, then delivery-location map (pin or search, "Skip"), then a 4-card intro carousel, then the
  notification permission prompt, then a "Gift Registry" pop-up. That is five interruptions before the home feed.
- **Service strip (top of home, scrolls sideways):** noon (marketplace), supermall (brands, about 90 min), noon Food,
  Minutes (live 10–15 min ETA in the icon), Grocery, Car, Instant services, noon send, Dine Out, noon wash, noon Meo.
- **Home:** address bar ("You seem far away from this location"), search with camera (visual search), a seasonal banner
  carousel with "Ad" tiles, and deal chips (End of Year Sale, grocery, phones, beauty).
- **Bottom nav (marketplace):** Home, Categories (grid of 12+ departments), an unlabelled centre gift icon (a seasonal brand
  campaign page), Account, and Cart.
- **Search results:** tabs noon (Wide assortment), supermall (Direct from brand), express (Fulfilled by noon), and Source. Sort
  and Filter float at the bottom.
- **Product page:** warehouse photos ("Shot at noon warehouse by magic lens"), Price History, 4-instalment price, stock count,
  a dated delivery promise, "Newer model available", payment cashback, Extended Warranty upsell, a "Hassle free shopping"
  returns and warranty badge, and Cash on Delivery.
- **Cart:** per-store block, a live ETA per item, the warranty upsell again, "Send items as a gift", and the total. The fee
  breakdown opens only when you tap the total.
- **Account (logged out):** Log in, Create new account, a small "Policies" link, and social icons. Policies opens Terms of use,
  Terms of sale, Privacy, Warranty policy, Return policy, and Customer happiness center.
- **Help centre:** an in-app web view of a knowledge base (search, Contact Us, About noon, noon One, …) with a floating "+"
  button.
- **noon Food:** its own nav (Home, New launch, Top deals, AED 15 Deals, Account), a "Food social" friend-sharing pop-up and a
  cuisine quiz pop-up on entry, offer tiles, restaurant pages with an ETA, a "might be longer" warning, and scheduling.
- **Minutes:** its own nav (Home, Categories, a brand tab, Prints, Deal Zone), a promo pop-up on entry, and a "50% off your
  first 4 orders" ladder with orders 2–4 locked.
- **Offers and rewards seen:** promo codes on banners, noon One (paid membership: free delivery, streaming), noon One credit
  card cashback, "Best Price with offers", and the Minutes first-order ladder.

## Funnels walked

1. Onboarding and first launch
2. Login and sign-up (KYC is not reached; the app only asks for an email)
3. Discovery: search, results, product page
4. Cart and checkout (stopped at the login wall; nothing paid or placed)
5. Returns and refunds: what a customer can learn about getting their money back (**the funnel this project is about**)
6. Help and support
7. Account and settings (logged out)
8. Offers and rewards
9. noon Food: entry to a restaurant page
10. Minutes: entry

## Step table

| Funnel | Step | Screen file | Taps | Seconds | What slowed or confused a customer here |
|---|---|---|---|---|---|
| Onboarding | Blank map while loading | 00_launch_map.png | 0 | 6 | About 6 s of an unlabelled map with no spinner or text. It looks frozen. |
| Onboarding | Select your country | 01_onboard_location.png | 1 | 4 | Clear list of 7 countries. Fine. |
| Onboarding | Confirm country | 02_onboard_after_country.png | 1 | 3 | A second screen just to confirm the same choice. |
| Onboarding | Place delivery pin | 03_onboard_next.png | 1 | 8 | Asks for an address before showing any product. "Zoom in to place the pin" is hard to do with one thumb. Skip is a small underlined link. |
| Onboarding | Intro carousel | 04_onboard_carousel.png | 1 | 4 | Marketing slides between the customer and the store. |
| Onboarding | Notification prompt | 05_home_notif_prompt.png | 1 | 3 | System permission asked before the customer has seen any value. |
| Onboarding | Gift Registry pop-up | 06_home_popup_registry.png | 1 | 3 | Fifth interruption. A feature nobody asked for, shown before the first product. |
| Discovery | Home feed | 07_home.png | 0 | 5 | Two of the first visible tiles are labelled "Ad". The service strip hides 7 of its 11 services off-screen. |
| Discovery | Service strip | 08_home_verticals.png, 09_home_verticals2.png | 2 | 6 | 11 services with similar wordmarks. Nothing explains supermall vs express vs noon. |
| Login | Log in screen | 11_login.png | 1 | 4 | Single "Email or phone" field. Clear. |
| Login | Number typed | 12_login_number.png | 1 | 6 | Typing "+91…" was silently rewritten to "+971 91…". The country code is guessed from the store, not from what was typed. |
| Login | Country-code picker | 13_login_countrycode.png | 3 | 10 | You must search the list to find India. |
| Login | Phone rejected | 14_login_phone_blocked.png | 1 | 5 | "Logging in with phone number is not available" shows only **after** the number is entered. The screen invited a phone number. |
| Sign-up | Sign up with email | 37_signup_start.png | 1 | 5 | One checkbox bundles "agree to the Privacy Policy" **and** "consent to receiving marketing". You can't accept one without the other. |
| Discovery | Search, empty state | 26_search_empty.png | 1 | 2 | Empty search shows two ads, no recent or trending searches. |
| Discovery | Suggestions | 27_search_suggest.png | 1 | 3 | Good: suggestions with thumbnails. |
| Discovery | Results | 28_search_results.png | 1 | 5 | The first 4 cards are sponsored (a brand block plus 2 "Ad" tiles). Four store tabs (noon, supermall, express, Source) add a choice the customer can't judge. |
| Discovery | Product page, top | 29_pdp_top.png | 1 | 8 | Strong: real warehouse photos, price history, instalments. |
| Discovery | Delivery block | 30_pdp_delivery_returns.png | 1 | 4 | Delivery is promised to the minute ("GET IN 1 HR 22 MINS") or to a date ("Get it by 28 Dec"). Compare this with the refund, below. |
| Returns | Returns badge | 31_pdp_returns_badge.png | 1 | 3 | "Easy returns within 14 days". The Return Policy says **15** days (screen 20). |
| Returns | "Which items can be returned?" sheet | 32_pdp_returns_sheet.png | 1 | 10 | Says "Product is unused and in its original packaging" is enough. The policy for electronics says the box must be **sealed and unopened** (screen 16). No word on how long the refund takes. |
| Cart | Added-to-cart sheet | 33_cart_added.png | 1 | 4 | The warranty upsell is shown a second time before "View cart". |
| Cart | Cart | 34_cart.png | 1 | 6 | Item AED 119.00, total AED 122.49, with no visible reason. The discount reads 14% on the product page and 15% here. |
| Cart | Fee breakdown | 35_cart_total_breakdown.png | 1 | 4 | A "supermall Service Fee" of AED 3.49 appears only after tapping the dotted total. |
| Checkout | Login wall | 36_checkout_login_wall.png | 1 | 2 | Guest checkout isn't offered. With phone login blocked (14), a non-UAE number can't get past this point except by email. |
| Account | Logged-out account | 10_account.png | 1 | 4 | No Orders, Returns or Help entries until you log in. "Policies" is small grey text. |
| Returns | Policies sheet | 15_help_policies.png | 1 | 3 | The return policy and the "Customer happiness center" sit under "Policies", next to legal pages. |
| Returns | Return Policy, top | 16_returns_policy_top.png | 1 | 20 | Long legal page. Electronics: "If… the product's original box was opened… we will decline the refund and return the product back to you." |
| Returns | Policy, categories | 17_returns_policy_mid.png | 2 | 20 | Category-by-category rules. The customer must find their own category in a long scroll. |
| Returns | Policy, refund timing | 20_returns_policy_timeline.png | 2 | 25 | The refund time comes in three pieces in one paragraph: "up to one week… to reach us", "up to two (2) business days… to receive and process", "five (5) to seven (7) business days for the refund to get credited". The customer has to add them up. Nothing gives a date. A declined return is held 3 business days, then "sent for disposal" with "no compensation". |
| Returns | Policy, refund FAQ | 18_returns_policy_process.png | 2 | 15 | 8 collapsed FAQs about refund methods (credits, cash, BNPL, card instalments, partial refunds). |
| Returns | "How can I stay updated on my refund status?" | 19_returns_refund_status_faq.png | 1 | 8 | The answer is "visit My Account". The status is only "Approved/Declined". If it hasn't changed after "the processing time for your payment method", the customer should contact noon. If it is Approved but no money has arrived, the customer should "contact your bank". The customer does the date sums and the chasing. |
| Help | Customer happiness center | 21_help_center.png | 2 | 6 | A web page inside the app: two noon logos and two menus stacked, and the first card is "Contact Us – 1 Article". |
| Help | Search "refund" | 22_help_search_refund.png | 3 | 6 | 25 results for "refund", mixing noon Med, noon One and marketplace articles. |
| Help | "Return and Refund Process" article | 23_help_return_process_article.png | 1 | 15 | Steps start with "Log in… go to Returns" and "Click Create a New Return". |
| Help | Article, refund part | 24_help_return_steps.png | 1 | 10 | "Refunds are processed after quality checks… track the refund under Orders → Track Refund". No timeline: it links back to the Return Policy for "return timelines". Shows "Updated: 1 year ago". A public rich-text comment box sits under the article. |
| Help | "+" contact button | 25_help_chat_blank.png | 1 | 10 | Opens a blank grey panel with only an ×. It stayed empty for 8+ s. The only contact path visible in the article is broken. |
| Offers | Centre gift tab | 39_offers_center_tab.png | 1 | 4 | The middle nav slot has no label. It opens one brand's gift-set campaign. |
| Discovery | Categories tab | 38_categories.png | 1 | 3 | Clear image grid. Fine. |
| noon Food | Entry pop-up 1 | 40_food_popup_social.png | 1 | 5 | "Food social": the friend-sharing toggle is already **on**, and it asks for a phone number and contacts ("Next, tap Allow"). |
| noon Food | Entry pop-up 2 | 41_food_popup_cuisines.png | 1 | 4 | A second pop-up straight after: "Share your top 3 cuisines". |
| noon Food | Food home | 42_food_home.png | 1 | 5 | Busy but scannable. Separate bottom nav from the marketplace. |
| noon Food | Restaurant page | 43_food_restaurant.png | 1 | 6 | "Delivery time might be longer due to high demand" next to "25–35 mins". This matches the review about ETAs being revised after ordering (RESEARCH.md, Trustpilot 24 Feb 2026). A "schedule your order" tooltip covers the ETA. |
| Minutes | Entry pop-up | 44_minutes_popup.png | 1 | 3 | A third full-screen promo, on the third service opened. |
| Minutes | Minutes home | 45_minutes_home.png | 1 | 5 | Clear "50% off your first 4 orders" ladder. The distance banner ("Your address is … km away from your location") repeats the address warning in a third wording. |

## Where customers drop

- **Onboarding:** the delivery-pin map (03): an address is demanded before any product is shown, and the second, third and
  fourth interruptions (04–06) come right after it.
- **Login and sign-up:** phone login rejected only after the number is typed (14). The customer is pushed to email, and
  sign-up bundles marketing consent into the privacy checkbox (37).
- **Discovery:** the search results (28), where the first four cards are ads and four store tabs ask a question the customer
  can't answer.
- **Cart and checkout:** the AED 3.49 service fee that appears only inside a tap-to-open breakdown (35), then the login wall (36).
- **Returns and refunds:** the refund-timing paragraph (20). No screen gives a refund date. The customer has to add "up to one
  week" + "up to two business days" + "five to seven business days" and then watch a status that only says Approved or Declined (19).
- **Help and support:** the "+" contact button that opens a blank panel (25). The customer who has done the reading and still
  has no refund hits a dead end.
- **Account and settings:** the logged-out Account tab (10) hides Orders, Returns and Help behind login. The return policy is
  under "Policies".
- **Offers and rewards:** the unlabelled centre tab (39) is one brand's campaign, not a rewards hub. The useful offers are
  spread across banners, product-page tiles and the Minutes ladder.
- **noon Food:** two pop-ups in a row on entry (40, 41), the first with sharing switched on by default.
- **Minutes:** the entry promo pop-up (44).

## Friction points

1. **A refund has no date, only a sum to do yourself** (20_returns_policy_timeline.png, 19_returns_refund_status_faq.png,
   24_help_return_steps.png). Delivery is promised to the minute (30_pdp_delivery_returns.png: "GET IN 1 HR 22 MINS", "Get it by
   28 Dec"). The refund is spread over three clauses ("up to one week" in transit, "up to two (2) business days" to process,
   "five (5) to seven (7) business days" to credit). Status is only "Approved/Declined". The customer is told to wait until "the
   processing time for your payment method has passed" and then contact noon, or their bank. A customer who has already paid and
   sent the item back has no day to plan around and no way to tell "late" from "normal".
2. **The return rules disagree with each other** (31_pdp_returns_badge.png, 32_pdp_returns_sheet.png, 16_returns_policy_top.png).
   The product page says 14 days. The policy says 15. The product page says "unused and in its original packaging". The
   electronics policy says the box must be "sealed and unopened", or "we will decline the refund and return the product back to
   you". A customer who opened a phone box to check it is promised one thing at purchase and refused at pickup. This matches the
   Trustpilot complaints in RESEARCH.md (returns rejected for opened or activated phones and cameras).
3. **When the refund is late, the help path ends in a blank screen** (15_help_policies.png, 21_help_center.png,
   25_help_chat_blank.png). Help hides under "Policies". The help centre is a web page with two headers. "refund" returns 25 mixed
   articles. The article's "+" contact button loaded nothing. Weak support is the top review theme in RESEARCH.md.
4. **A declined return can be destroyed after 3 business days** (20_returns_policy_timeline.png). If both redelivery attempts fail,
   the item is held "for three (3) business days only" and then "sent for disposal… no compensation will be provided". The
   customer learns this only by reading the full policy. Nothing on the product page or the returns sheet warns them.
5. **Five interruptions before the first product** (03_onboard_next.png through 06_home_popup_registry.png), and two more on
   entering noon Food (40, 41) and one more on Minutes (44). The noon Food one turns friend-sharing on by default and asks for
   contacts.

## What the app does well

- Product pages build trust: real warehouse photos ("Shot at noon warehouse by magic lens"), Price History, stock counts, and a
  delivery promise to the minute or the date (29, 30).
- The returns sheet on the product page (32) is a good pattern: clear ticks and crosses for what qualifies. It only needs the
  refund date and the policy's real conditions added.
- Search suggestions with thumbnails (27) and a clean Categories grid (38) make finding products quick. Minutes' locked
  first-four-orders ladder (45) shows progress clearly.

## Privacy

I looked at every saved screen. These stay only in `research/screens/` (never committed):

- 11_login.png and 37_signup_start.png: the keyboard autofill shows a personal email address.
- 12_login_number.png and 14_login_phone_blocked.png: Aditya's phone number is in the field.
- 45_minutes_home.png: shows the distance between the phone's real location and the store address.
- 24_help_return_steps.png: shows a noon employee's name as the article author.
- 44_minutes_popup.png: a real person in an advert.

The others show only noon's public pages and noon's default Downtown Dubai pin. No name, phone, email, order, payment method
or real address appears.

The cropping tools (`sips`, Python/Pillow) were blocked in this run, so nothing could be cropped or blurred. Instead, only screens
with nothing personal on them were copied unchanged to `report/screens/`:

05_home_notif_prompt, 06_home_popup_registry, 10_account, 15_help_policies, 16_returns_policy_top, 19_returns_refund_status_faq,
20_returns_policy_timeline, 23_help_return_process_article, 25_help_chat_blank, 28_search_results, 30_pdp_delivery_returns,
31_pdp_returns_badge, 32_pdp_returns_sheet, 35_cart_total_breakdown, 36_checkout_login_wall, 43_food_restaurant.

I read 10_account and 35_cart_total_breakdown again from `report/screens/` to confirm. The rest are byte-for-byte copies of raw
screens I read during the walk. They still show the phone's status bar (clock, battery, network icons), which is not personal.
The phone-rejected screen (14) and the article with the author's name (24) are not in `report/screens/`. If the deck needs them,
redact the number field and the author line first.

Personal details removed: yes
