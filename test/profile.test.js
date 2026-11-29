import assert from 'node:assert/strict'
import { existsSync } from 'node:fs'
import { test } from 'node:test'
import { aiCaseStudies, aiExperienceTopic } from '../src/ai-experience.js'
import { caseStudies } from '../src/case-studies.js'
import { faqTopics, findAnswerTopic, profile, topics } from '../src/profile.js'
import { getSuggestions } from '../src/suggestions.js'

test('AI-related questions take priority over generic and employer keywords', () => {
  for (const question of [
    'What is your AI experience?',
    'How do you use AI in software development?',
    'What AI tools do you use?',
    'Do you use OpenAI Codex or Claude Code?',
    'What is your agentic development workflow?',
    'How do you validate AI-generated code?',
    'Can you automate business workflows?',
    'What AI projects are you working on?',
    'How do you approach AI-assisted development for Laravel?',
    'Did you use AI at Kotis Design?',
  ]) assert.equal(findAnswerTopic(question), aiExperienceTopic, question)
})

test('existing prompts, employer lookups and fallback still work', () => {
  for (const topic of [...topics, ...faqTopics]) assert.equal(findAnswerTopic(topic.prompt)?.id, topic.id, topic.prompt)
  assert.equal(findAnswerTopic('Tell me about Gold Coast Websites').id, 'employer-0')
  assert.equal(findAnswerTopic('Can you show me your work?').id, 'projects')
  assert.equal(findAnswerTopic('Can you explain gravity?'), undefined)
})

test('AI case studies have explicit status and unique route slugs', () => {
  assert.deepEqual(aiCaseStudies.map(study => study.status), ['Planning / in development', 'Planning', 'Practical experience', 'Practical experience'])
  assert.equal(new Set([...caseStudies, ...aiCaseStudies].map(study => study.slug)).size, caseStudies.length + aiCaseStudies.length)
  assert.equal(aiExperienceTopic.workflow.length, 6)
})

test('suggestions retain the two-topic, one-client and one-recruiter mix', () => {
  assert.ok(getSuggestions().some(topic => topic.id === 'ai'))
  for (const current of [undefined, ...topics, ...faqTopics]) {
    const suggestions = getSuggestions(current)
    assert.deepEqual(suggestions.map(topic => topic.category), [undefined, undefined, 'client', 'recruiter'])
    assert.equal(new Set(suggestions.map(topic => topic.id)).size, 4)
    assert.ok(suggestions.every(topic => topic.id !== current?.id))
  }
})

test('both résumé links resolve to public files', () => {
  const answer = findAnswerTopic('Can I download your résumé?')
  assert.deepEqual(answer.links.map(([, href]) => href), [`./${profile.resume}`, `./${profile.resumeDocx}`])
  for (const [, href] of answer.links) assert.ok(existsSync(new URL(href, new URL('../public/', import.meta.url))))
})
