package llm_guardrail

import (
	"strings"
	"testing"

	"github.com/stretchr/testify/assert"
)

func TestExtraGitHubToken(t *testing.T) {
	token := "ghp_" + strings.Repeat("a1B2", 9) // fake: 36 characters

	out := ExtraRedact("push with " + token + " today")

	assert.Equal(t, "push with [REDACTED:github_token] today", out)
	assert.NotContains(t, out, token)
}

func TestExtraGitHubTokenTooShort(t *testing.T) {
	in := "the prefix ghp_abc is not a token"

	assert.Equal(t, in, ExtraRedact(in))
}