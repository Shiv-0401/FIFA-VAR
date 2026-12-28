# VAR & Offside AI Failure Audit: 2026 FIFA World Cup

**Author:** Shiv Patel  
**Institution:** Rutgers University  
**Date:** July 2026 (revised December 2026 after fact-checking every incident against FIFA and ESPN)  
**Repository:** https://github.com/Shiv-0401/FIFA-VAR

---

## Abstract

This report audits 11 controversial VAR decisions at the 2026 FIFA World Cup, involving VAR review, semi-automated offside technology, connected-ball (chip-in-ball) technology and the 3D offside broadcast graphic. Every incident has been checked against FIFA or ESPN reporting, and its sources are stored with it in the dataset. Each incident is classified against the NIST AI Risk Management Framework and given a CISA-style infrastructure risk rating.

The most common failure type in the dataset is rule misapplication (3 incidents), followed by sensor tracking error and false negative (2 each). The mean severity score is 3.82 out of 5, and 5 of the 11 incidents are recorded as having affected the outcome. Three incidents are marked **disputed**: they were controversial, but the sources judged the VAR call correct. They include the two highest-severity incidents (5/5), Iran vs Egypt and Portugal vs Croatia, and Mexico vs England (4/5). A z-score screen flags six teams and one venue (Toronto Stadium) for further review. With 1–2 incidents per team or venue, these flags are leads, not evidence of bias. The Toronto flag in particular rests on a single, disputed incident.

---

## 1. Introduction

AI-assisted systems were part of officiating at the 2026 World Cup. The incidents in this dataset involve VAR review, semi-automated offside technology, connected-ball technology that detects touches on the ball, and the broadcast 3D offside graphic.

No structured public VAR incident log was available, so this project compiles controversial decisions by hand. It records each one in a fixed schema and classifies it with the NIST AI Risk Management Framework and a CISA-style infrastructure risk rating. The aim is a structured, reproducible incident register that can be checked against its sources.

---

## 2. Methodology

### 2.1 Data collection

**Matches.** Fixtures, scores and kickoff times (UTC) come from the football-data.org API (competition code `WC`). The API returns no venues. The venues of the 11 matches linked to incidents were taken from FIFA match pages, each recorded with its URL in `matches_cleaned.csv`.

**Incidents.** Incidents were compiled by hand and then fact-checked against FIFA and ESPN reporting: date, teams, players, what happened and the outcome. Fact-checking led to these changes:

- 10 incident dates were corrected to the local match date.
- Unsourced claims were removed or corrected in 5 incidents.
- One incident (Belgium vs Senegal) was rewritten, because the incident first recorded could not be found and the sources describe a different VAR decision in that match.
- Three incidents were removed because no source could confirm them as described.

Every remaining incident lists its sources in the `source_url` column.

### 2.2 Incident schema

Each incident has 15 core fields:
- match context
- AI system
- failure type
- NIST AI RMF notes
- CISA infrastructure risk
- severity score
- outcome impact
- technical and policy countermeasures

Four further fields support verification:
- `match_ref`: the linked fixture
- `source_url`
- `disputed`
- `verification_note`

**Failure types** come from a controlled vocabulary:
- `false_positive`
- `false_negative`
- `sensor_tracking_error`
- `human_override_error`
- `delayed_decision`
- `communication_failure`
- `rule_misapplication`
- `other`

**Severity scores** use the scale defined in `src/classification.py`:
- 5: Directly changed a match outcome (goal, red card, result)
- 4: Caused an incorrect decision with in-game consequences
- 3: Contributed to an incorrect decision, outcome unclear
- 2: Minor disruption, decision unaffected
- 1: No effect on play or officiating decision

Failure type, severity, outcome impact, NIST notes and countermeasures are the author's classifications. They are not facts reported by the sources.

### 2.3 NIST AI RMF application

Each incident carries a note for each of the four core functions of the NIST AI Risk Management Framework:
- **Map:** What AI system was deployed and in what context?
- **Measure:** How severe was the failure and what was its impact?
- **Manage:** How was the failure handled in real time?
- **Govern:** What policies or protocols were in place?

### 2.4 CISA infrastructure risk

Each incident has a qualitative infrastructure risk rating (`cisa_infrastructure_risk`) of Low, Medium or High.

### 2.5 Linking incidents to matches

Each incident is linked to one fixture (`match_ref`). The link requires the same pair of teams and an incident date that equals the kickoff's local date in the host time zones. All 11 incidents link to exactly one fixture.

### 2.6 Bias screening

A z-score screen is run across teams and venues. A team or venue is flagged if its incident count or mean severity is 1.5 or more standard deviations from the average of all teams (or venues) in the dataset.

---

## 3. Findings

### 3.1 Failure type distribution

| Failure type | Incidents |
|---|---|
| Rule misapplication | 3 |
| Sensor tracking error | 2 |
| False negative | 2 |
| False positive | 1 |
| Human override error | 1 |
| Delayed decision | 1 |
| Other | 1 |
| Communication failure | 0 |

### 3.2 The incidents

| Case | Date | Match | Stage | Venue | Severity | Outcome affected |
|---|---|---|---|---|---|---|
| VAR-2026-001 | 2026-06-26 | Iran vs Egypt | Group | Seattle Stadium | 5 (disputed) | Yes |
| VAR-2026-002 | 2026-06-27 | Colombia vs Portugal | Group | Miami Stadium | 4 | Yes |
| VAR-2026-003 | 2026-07-02 | Portugal vs Croatia | Round of 32 | Toronto Stadium | 5 (disputed) | Yes |
| VAR-2026-004 | 2026-06-13 | Switzerland vs Qatar | Group | San Francisco Bay Area Stadium | 3 | Unclear |
| VAR-2026-005 | 2026-06-24 | Brazil vs Scotland | Group | Miami Stadium | 3 | No |
| VAR-2026-006 | 2026-06-16 | France vs Senegal | Group | New York New Jersey Stadium | 3 | Unclear |
| VAR-2026-007 | 2026-07-01 | USA vs Bosnia and Herzegovina | Round of 32 | San Francisco Bay Area Stadium | 4 | Yes |
| VAR-2026-008 | 2026-06-25 | Germany vs Ecuador | Group | New York New Jersey Stadium | 4 | No |
| VAR-2026-009 | 2026-07-01 | Belgium vs Senegal | Round of 32 | Seattle Stadium | 4 | Yes |
| VAR-2026-010 | 2026-06-23 | Ghana vs England | Group | Boston Stadium | 3 | Unclear |
| VAR-2026-011 | 2026-07-05 | Mexico vs England | Round of 16 | Mexico City Stadium | 4 (disputed) | No |

What happened, as recorded in the dataset:

- **001 Iran vs Egypt:** Shoja Khalilzadeh scored in the 93rd minute, but VAR ruled the goal out for offside in stoppage time. Iran finished third in Group G and were eliminated two days later, when Algeria and Austria drew 3-3.
- **002 Colombia vs Portugal:** Davinson Sánchez's goal was flagged offside by the assistant referee, and a semi-automated offside check confirmed he was offside by a toe.
- **003 Portugal vs Croatia:** Gvardiol's stoppage-time equaliser was disallowed after chip-in-ball technology detected that Igor Matanović had touched the ball, making Pašalić offside in the buildup. Croatia were eliminated.
- **004 Switzerland vs Qatar:** A technical outage meant the semi-automated 3D offside graphic was never broadcast for an offside decision.
- **005 Brazil vs Scotland:** Vinícius Júnior's goal was ruled out by VAR in the 22nd minute for a foul on Jack Hendry in the buildup. Brazil won 3-0.
- **006 France vs Senegal:** VAR recommended an on-field review after Sadio Mané's tackle on Mbappé. The referee kept the original no-penalty decision.
- **007 USA vs Bosnia and Herzegovina:** Folarin Balogun was sent off in the 64th minute after a VAR review. FIFA suspended his one-match ban on probation, clearing him for the round of 16 against Belgium. President Trump had asked FIFA to review the card, and UEFA said FIFA had "crossed a red line".
- **008 Germany vs Ecuador:** Germany's goal stood although Pavlović's high boot seemingly caught Ecuador midfielder Pedro Vite's head in the buildup. VAR checked and did not intervene.
- **009 Belgium vs Senegal:** Belgium were awarded a penalty in extra time after a VAR check found that Lamine Camara made contact with Youri Tielemans. The incident came in the 120th minute, and Tielemans scored the penalty after a seven-minute review.
- **010 Ghana vs England:** Ghana were denied a penalty for Ezri Konsa's 79th-minute challenge on Prince Adu. VAR did not intervene, judging the on-field no-foul call not a clear error.
- **011 Mexico vs England:** Jarell Quansah was sent off in the 54th minute after a VAR on-field review for a late challenge on Jesús Gallardo, and was banned for two matches.

### 3.3 Disputed calls

Three incidents are in the register because they were controversial. In each case, though, the sources judged the VAR call correct:

- **001 Iran vs Egypt:** ESPN's VAR review called it "a correct factual intervention by VAR". The goalkeeper had advanced, leaving only one defender between Khalilzadeh and the goal line.
- **003 Portugal vs Croatia:** FIFA stated the decision was correct, because ball data showed Matanović's touch. ESPN's VAR review said the outcome followed Law 11: Veiga's deflection was not a deliberate play, so it did not reset offside.
- **011 Mexico vs England:** ESPN's VAR review called it "a clear red card challenge by Quansah and a good use of VAR": the challenge met the criteria of speed, intensity and high contact.

001 and 003 are the only two incidents with a severity of 5, so they also account for the highest scores in the team and venue screening below.

### 3.4 Severity by team

The mean severity per team covers every incident a team appears in:

| Team | Mean severity | Incidents |
|---|---|---|
| Croatia | 5.0 | 1 |
| Iran | 5.0 | 1 |
| Egypt | 5.0 | 1 |
| Portugal | 4.5 | 2 |

Seven teams have a mean of 4.0 (one incident each): Belgium, Bosnia and Herzegovina, Mexico, Germany, Ecuador, Colombia and USA. The dataset does not record which team a decision favoured, so a team's mean severity says nothing about whether it gained or lost from VAR.

### 3.5 Bias screening results

**By team:** six teams cross the 1.5 threshold:

| Team | Incidents | Mean severity | Count z | Severity z |
|---|---|---|---|---|
| Croatia | 1 | 5.0 | −0.42 | 1.67 |
| Egypt | 1 | 5.0 | −0.42 | 1.67 |
| Iran | 1 | 5.0 | −0.42 | 1.67 |
| Portugal | 2 | 4.5 | 2.25 | 0.96 |
| England | 2 | 3.5 | 2.25 | −0.44 |
| Senegal | 2 | 3.5 | 2.25 | −0.44 |

Croatia, Egypt and Iran are flagged on severity, each from a single incident, and those incidents are the two disputed calls. Portugal, England and Senegal are flagged on count, because they appear in two incidents each while most teams appear in one. One of each of Portugal's and England's two incidents is disputed (003 and 011).

**By venue:** one venue is flagged, **Toronto Stadium**, with a severity z of 1.66. The flag rests on a single incident: Portugal vs Croatia (003), which is disputed, because FIFA stated the call was correct. The 11 incidents are spread over 7 stadiums with 1–2 incidents each. The flag is a product of that small sample, not a pattern at the venue.

### 3.6 Infrastructure risk

Nine incidents are rated Low and two are rated Medium:

- **004 Switzerland vs Qatar:** a technical outage meant the 3D offside graphic was never broadcast.
- **007 USA vs Bosnia and Herzegovina:** FIFA suspended Balogun's one-match ban on probation. President Trump had asked FIFA to review the card.

---

## 4. Recommendations

The countermeasures below are the ones recorded in the dataset for each incident. They are the author's proposals, not recommendations from the sources.

| Case | Technical | Policy |
|---|---|---|
| 001 | Increase camera angles and resolution for stoppage-time offside calls | Introduce a formal review request mechanism for match-deciding VAR calls |
| 002 | Introduce a minimum margin threshold before offside is called | FIFA to publish official tolerance guidelines for semi-automated offside decisions |
| 003 | Improve transparency of chip-in-ball touch detection with public data release | Clarify laws around deliberate vs undeliberate touch in offside buildup scenarios |
| 004 | Implement redundant backup systems for broadcast AI graphics in all venues | Mandate FIFA contingency protocol for AI system outages during live matches |
| 005 | Develop objective contact force thresholds for VAR foul detection | Standardize VAR intervention criteria for foul calls across all matches |
| 006 | Improve VAR communication clarity to referees during on-field reviews | Require referees to provide documented justification when overriding VAR recommendations |
| 007 | Automate and publish disciplinary decision logs to prevent opaque overrides | Require FIFA to publish transparent criteria for any suspension of automatic bans |
| 008 | Implement automatic VAR trigger for incidents involving head contact in goal buildups | Mandate VAR review for any play with possible head contact in the buildup to a goal |
| 009 | Show the reviewed angles on stadium screens during long checks | Publish review-duration data for VAR checks |
| 010 | Improve contact detection sensitivity in penalty area review system | Mandate on-field review for all penalty area contact incidents involving visible player contact |
| 011 | Develop objective severity scoring for VAR disciplinary reviews | Allow teams one formal challenge per match for VAR disciplinary decisions |

---

## 5. Limitations

**Sample size.** 11 incidents is a small dataset. Every team and venue flag in section 3.5 rests on one or two incidents, and should be read as a lead for further investigation, not a finding.

**Disputed calls.** Three incidents, including the two highest-severity ones, are calls the sources judged correct. Any result driven by severity 5 scores (the Croatia, Egypt and Iran team flags and the Toronto venue flag) depends on how the two disputed severity-5 incidents are classified.

**Source dependency.** Incident facts come from FIFA and ESPN reporting. That includes FIFA's own statements about its decisions. FIFA does not release internal VAR logs, model outputs or sensor data, so incidents are checked against public reporting, not against the systems' own records.

**Classification is judgement.** Failure type, severity, outcome impact, infrastructure risk, NIST notes and countermeasures are the author's classifications. The sources back the facts of each incident, not these assessments. Where a NIST note states something no source covers, it is worded as the author's assessment ("In my assessment…").

**Coverage.** The register holds the incidents compiled and verified for this audit. It is not a complete log of VAR decisions at the tournament.

**Scope.** The audit covers VAR and related officiating technology only.

---

## 6. Conclusion

The verified dataset holds 11 controversial VAR decisions from the 2026 World Cup, each linked to its fixture and venue and backed by FIFA or ESPN sources. Rule misapplication is the most common failure type recorded. The mean severity is 3.82, and 5 incidents are recorded as having affected the outcome.

The two most severe incidents are disputed, along with Mexico vs England: the sources judged all three calls correct. The screening flags for Croatia, Egypt, Iran and Toronto Stadium all trace back to those two incidents, and none of the team or venue flags rests on more than two incidents. With a sample this small, the register is most useful as a sourced, structured record of each decision, not as evidence of patterns across teams or venues.

---

## References

### Frameworks and data

1. NIST. (2023). AI Risk Management Framework (AI RMF 1.0). National Institute of Standards and Technology.
2. CISA. (2023). Roadmap for Artificial Intelligence. Cybersecurity and Infrastructure Security Agency.
3. football-data.org. (2026). Football Data API: 2026 FIFA World Cup match data.

### Incident sources (as stored in `data/cleaned/var_errors.csv`)

- **001 Iran vs Egypt**
  - FIFA: [Egypt 1-1 IR Iran match report](https://www.fifa.com/en/tournaments/mens/worldcup/canadamexicousa2026/articles/egypt-ir-iran-match-report-highlights)
  - ESPN: [Algeria and Austria's dramatic draw sends Iran out of World Cup](https://www.espn.com/soccer/story/_/id/49203568/algeria-austria-iran-2026-world-cup-draw-advance-eliminated)
  - ESPN: [World Cup VAR review](https://www.espn.com/soccer/story/_/id/49027532/world-cup-2026-var-review-red-card-penalty-handball-goal-line-technology)
- **002 Colombia vs Portugal**
  - ESPN: [Colombia 0-0 Portugal](https://www.espn.com/soccer/match/_/gameId/760481/portugal-colombia)
- **003 Portugal vs Croatia**
  - ESPN: [Portugal 2-1 Croatia](https://www.espn.com/soccer/match/_/gameId/760496/croatia-portugal)
  - ESPN: [FIFA: VAR correctly denied Croatia equaliser against Portugal](https://www.espn.com/soccer/story/_/id/49256422/fifa-var-correctly-denied-croatia-equaliser-portugal)
  - ESPN: [World Cup VAR review](https://www.espn.com/soccer/story/_/id/49027532/world-cup-2026-var-review-red-card-penalty-handball-goal-line-technology)
- **004 Switzerland vs Qatar**
  - ESPN: [FIFA blames 'technical outage' for World Cup VAR controversy in Qatar vs. Switzerland](https://www.espn.com/soccer/story/_/id/49059323/fifa-blames-technical-outage-world-cup-var-controversy-qatar-switzerland)
- **005 Brazil vs Scotland**
  - FIFA: [Scotland 0-3 Brazil match report](https://www.fifa.com/en/tournaments/mens/worldcup/canadamexicousa2026/articles/scotland-brazil-match-report-highlights)
  - ESPN: [Vinícius Júnior leads Brazil rout of Scotland](https://www.espn.com/soccer/story/_/id/49169585/vinicius-junior-brazil-scotland-fifa-2026-world-cup-knockout)
- **006 France vs Senegal**
  - ESPN: [France 3-1 Senegal](https://www.espn.com/soccer/match/_/gameId/760432/senegal-france)
- **007 USA vs Bosnia and Herzegovina**
  - FIFA: [Statement from the Chairperson of the FIFA Disciplinary Committee, 6 July 2026](https://media.fifa.com/en/tournaments/mens/fwc2026/news/statement-from-the-chairperson-of-the-fifa-disciplinary-committee-6-july-2026)
  - ESPN: [USMNT's Balogun has red card suspended](https://www.espn.com/soccer/story/_/id/49277378/usmnt-folarin-balogun-red-card-suspended-belgium)
  - ESPN: [UEFA says FIFA 'crossed a red line'](https://www.espn.com/soccer/story/_/id/49284889/uefa-fifa-folarin-balogun-red-card-ban-overturned-usmnt)
- **008 Germany vs Ecuador**
  - ESPN: [Ecuador shock Germany, seal spot in World Cup knockout stage](https://www.espn.com/soccer/story/_/id/49179704/ecuador-germany-fifa-world-cup-2026-knockout-stage-group-e)
- **009 Belgium vs Senegal**
  - ESPN: [Belgium 3-2 Senegal](https://www.espn.com/soccer/match/_/gameId/760493/senegal-belgium)
  - ESPN: [Belgium vs Senegal as it happened](https://www.espn.com/soccer/story/_/id/49238481/belgium-vs-senegal-live-world-cup-2026-updates-round-32-clash)
  - FIFA: [Belgium 3-2 Senegal (AET)](https://www.fifa.com/en/tournaments/mens/worldcup/canadamexicousa2026/articles/belgium-senegal-review-highlights)
- **010 Ghana vs England**
  - FIFA: [England v Ghana match centre](https://www.fifa.com/en/match-centre/match/17/285023/289273/400021506)
  - ESPN: [Ghana coach: 'VAR went for coffee'](https://www.espn.com/soccer/story/_/id/49159828/ghana-england-2026-world-cup-penalty-carlos-queiroz)
- **011 Mexico vs England**
  - ESPN: [Quansah suspended for two World Cup matches after Mexico red card](https://www.espn.com/soccer/story/_/id/49315827/england-jarell-quansah-suspended-two-world-cup-matches-mexico-red)
  - ESPN: [World Cup VAR review: Quansah's red, Kane's penalty](https://www.espn.com/soccer/story/_/id/49283462/world-cup-2026-var-review-quansahs-red-kanes-penalty-did-ref-get-right)

Venue sources for each match are in the `source_url` column of `data/cleaned/matches_cleaned.csv`.
