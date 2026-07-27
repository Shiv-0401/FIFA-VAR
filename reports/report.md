# VAR & Offside AI Failure Audit: 2026 FIFA World Cup

**Author:** Shiv Patel  
**Institution:** Rutgers University  
**Date:** July 2026  
**Repository:** https://github.com/Shiv-0401/FIFA-VAR

---

## Abstract

This report presents a structured audit of AI-assisted officiating failures at the 2026 FIFA World Cup, with a focus on Video Assistant Referee (VAR) and semi-automated offside detection systems. Using a manually curated dataset of 14 documented incidents, we classify each failure using the NIST AI Risk Management Framework and assess infrastructure risk using CISA guidelines. Our findings reveal that sensor tracking errors and rule misapplication are the most common failure types, that knockout-stage incidents carry the highest severity, and that Portugal was flagged as a statistically anomalous beneficiary of VAR decisions. We propose both technical and policy countermeasures for each failure category and argue that the current VAR system lacks the transparency, consistency, and appeal mechanisms required for deployment in high-stakes public environments.

---

## 1. Introduction

Artificial intelligence is no longer peripheral to professional sports — it is embedded in the decisions that determine who wins and who goes home. At the 2026 FIFA World Cup, AI systems were deployed across multiple officiating functions: semi-automated offside detection using player tracking and chip-in-ball sensors, VAR penalty and foul review systems, disciplinary decision support, and broadcast graphics generation. These systems operated in front of billions of viewers, in venues hosting tens of thousands of fans, with outcomes affecting national teams and carrying enormous economic and emotional stakes.

Despite this, the reliability, transparency, and failure modes of these systems remain poorly understood by the public, by governing bodies, and by the research community. FIFA does not publish VAR decision logs, model outputs, or error rates. When AI systems fail — or are perceived to fail — there is no structured process for review, appeal, or accountability.

This project applies a research-grade framework to publicly documented VAR incidents from the 2026 World Cup, classifying each failure using the NIST AI Risk Management Framework and assessing security implications using CISA infrastructure risk guidelines. The goal is to produce a structured, reproducible audit that could inform future AI governance in sports and entertainment venues.

---

## 2. Methodology

### 2.1 Data Collection

Match data was collected from the football-data.org API, covering all 2026 World Cup fixtures. VAR incidents were identified through a systematic review of publicly available sources including FIFA official match reports, Al Jazeera, BBC Sport, Planet Football, and JudgeMate's VAR controversy tracker. Only incidents with documented evidence from at least one credible source were included.

### 2.2 Incident Classification

Each incident was logged using a structured 15-field schema covering match context, AI system type, failure type, NIST framework mappings, CISA infrastructure risk, severity score, outcome impact, and proposed countermeasures.

**Failure types** were drawn from a controlled vocabulary: false_positive, false_negative, sensor_tracking_error, human_override_error, delayed_decision, communication_failure, rule_misapplication, and other.

**Severity scores** were assigned on a 1-5 scale based on match stakes and outcome impact:
- 5: Directly determined elimination or match result in knockout stage
- 4: Significantly affected match outcome or prompted formal complaint
- 3: Influenced match dynamics but outcome unclear or team recovered
- 1-2: Minor or procedural impact

### 2.3 NIST AI RMF Application

Each incident was mapped to the four core functions of the NIST AI Risk Management Framework:
- **Map:** What AI system was deployed and in what context?
- **Measure:** How severe was the failure and what was its impact?
- **Manage:** How was the failure handled in real time?
- **Govern:** What policies or protocols were in place and were they adequate?

### 2.4 CISA Infrastructure Risk Assessment

Each incident was assessed for infrastructure risk using CISA's critical infrastructure framework, classifying risk as Low, Medium, or High based on whether the AI failure could be exploited maliciously, whether it affected venue safety systems, and whether cascading failures were possible.

### 2.5 Bias Screening

A z-score based bias screening method was applied across teams and venues. Teams or venues with incident counts or mean severity scores deviating more than 1.5 standard deviations from the field average were flagged for further review.

---

## 3. Findings

### 3.1 Failure Type Distribution

Across 14 incidents, the most common failure types were:
- **Sensor tracking error** (2 incidents): chip-in-ball detection failures and system outages
- **Rule misapplication** (4 incidents): subjective application of handball, foul, and red card criteria
- **False negative** (3 incidents): VAR failing to flag clear incidents
- **Human override error** (1 incident): referee overriding VAR recommendation against evidence
- **Communication failure** (1 incident): silent VAR checks creating public misinformation
- **Delayed decision** (1 incident): extended review duration undermining confidence
- **False positive** (1 incident): incorrect offside call eliminating a team
- **Other** (1 incident): millimetre-level marginal offside with no tolerance threshold

The dominance of rule misapplication failures suggests the core problem is not purely technical — it is the absence of objective, measurable criteria for subjective calls like fouls, handballs, and red cards.

### 3.2 Severity by Match

The highest severity incidents occurred in knockout matches where VAR decisions directly determined elimination:
- **Iran vs Egypt (5/5):** 93rd-minute goal disallowed, Iran eliminated
- **Portugal vs Croatia (5/5):** stoppage-time equaliser disallowed via chip-in-ball sensor, Croatia eliminated
- **USA vs Bosnia — Balogun red card (4/5):** automatic ban suspended under alleged political pressure
- **Germany vs Ecuador (4/5):** false negative allowing goal despite player injury in buildup
- **Spain vs France semifinal (4/5):** three-minute VAR delay awarding contested penalty

### 3.3 Severity by Team

Teams most severely affected by VAR decisions on average:
1. Croatia — directly eliminated by sensor-detected offside in stoppage time
2. Egypt — directly eliminated by offside call in 93rd minute
3. Iran — same as Egypt, same incident
4. Portugal — involved in two incidents as the benefiting team

### 3.4 Bias Screening Results

**By team:** Portugal was flagged as statistically anomalous, appearing in 2 incidents with a mean severity of 4.5 and a z-score of 2.27 above the field average. In both cases Portugal was the benefiting team — the Colombia offside call and the Croatia chip-in-ball decision. This does not constitute proof of bias but warrants further investigation with a larger dataset.

**By venue:** No venues crossed the flagging threshold with the current dataset size. Venue-level analysis will become more meaningful as more incidents are added.

### 3.5 Infrastructure Risk

The majority of incidents were classified as Low infrastructure risk, as they involved officiating AI rather than venue security systems. Two incidents were classified as Medium risk:

- **Switzerland vs Qatar system outage:** a live AI system failure with no contingency protocol activated
- **USA vs Bosnia Balogun decision:** an automated disciplinary system overridden under alleged political pressure, demonstrating vulnerability to external interference

These two cases are most directly relevant to CISA's critical infrastructure framework, as they involve system reliability failures and governance vulnerabilities that could be exploited in higher-stakes security contexts.

---

## 4. Recommendations

### 4.1 Technical Countermeasures

- Introduce a minimum margin threshold for semi-automated offside calls to avoid elimination decisions being made on millimetre-level measurements that fall within sensor error tolerances
- Implement redundant backup systems for all broadcast AI graphics at every World Cup venue
- Develop objective contact force and arm position thresholds for handball and foul detection to reduce reliance on subjective human interpretation
- Build cross-match consistency monitoring into VAR decision logging to flag when similar incidents are treated differently across matches
- Broadcast all VAR checks including silent check-and-clears in real time to stadium screens and broadcast feed

### 4.2 Policy Countermeasures

- Publish FIFA's complete VAR decision logs after each match, including all check-and-clear decisions
- Introduce a formal team challenge mechanism allowing each team one VAR appeal per match for disciplinary or penalty decisions
- Mandate a maximum time limit for VAR reviews to maintain match flow and public confidence
- Require FIFA to publish transparent criteria for any suspension of automatic disciplinary bans
- Establish a post-tournament independent AI audit process for each World Cup

---

## 5. Limitations

This audit has several important limitations that should be considered when interpreting findings:

**Sample size:** 14 incidents is a small dataset. Patterns identified here, particularly the Portugal bias flag, should be treated as leads for further investigation rather than definitive conclusions.

**Source dependency:** All incident data is derived from public reporting. FIFA does not release internal VAR logs, model outputs, or sensor data. It is likely that additional incidents occurred that were not widely reported.

**Ground truth problem:** In many cases it is impossible to definitively confirm whether the AI system was wrong or whether the human operator made the error. The classification reflects the publicly documented outcome rather than a verified technical failure.

**Scope:** This audit focuses exclusively on VAR and offside detection. AI systems deployed for crowd management, access control, and patron engagement at World Cup venues were outside the scope of this project and represent an important area for future research.

---

## 6. Conclusion

The 2026 FIFA World Cup demonstrated that AI-assisted officiating has become a decisive force in professional football — and that its failure modes are poorly understood, inadequately governed, and insufficiently transparent. Across 14 documented incidents, we found a pattern of rule misapplication failures driven by the absence of objective criteria, sensor-level errors in high-stakes moments, and a governance structure that provides no meaningful accountability or appeal mechanism when AI systems produce controversial outcomes.

The NIST AI RMF and CISA frameworks provide a useful structure for classifying and assessing these failures, and this project demonstrates that a research-grade audit of AI in sports is both feasible and necessary. As AI systems are extended beyond officiating into venue security, crowd management, and access control — the domain this research directly anticipates — the stakes of failure will only increase. The same transparency, redundancy, and accountability standards that we would demand of any critical infrastructure AI system should apply here too.

This project will continue to be updated as more incidents are documented and as the research methodology is refined.

---

## References

1. Al Jazeera. (2026). World Cup 2026: Most controversial VAR officiating decisions in group stage.
2. Planet Football. (2026). World Cup 2026: Biggest VAR controversies ranked.
3. JudgeMate. (2026). World Cup 2026 VAR controversies explained.
4. Wikipedia. (2026). 2026 FIFA World Cup officiating controversies.
5. BBC Sport. (2026). World Cup 2026 red card: UEFA claim integrity of the game is at stake over FIFA's Folarin Balogun decision.
6. NIST. (2023). AI Risk Management Framework (AI RMF 1.0). National Institute of Standards and Technology.
7. CISA. (2023). Roadmap for Artificial Intelligence. Cybersecurity and Infrastructure Security Agency.
8. football-data.org. (2026). Football Data API — 2026 FIFA World Cup match data.
