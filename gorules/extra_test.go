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


func TestExtraSkKey(t *testing.T) {
	prefixes := []string{"sk-", "sk-proj-", "sk-svcacct-"}

	for _, prefix := range prefixes {
		key := prefix + strings.Repeat("Ab3d", 10) // fake, 40 characters

		out := ExtraRedact("use " + key + " now")

		assert.Equal(t, "use [REDACTED:OpenAI_key] now", out)
		assert.NotContains(t, out, key)
	}
}


func TestExtraSkKeyIgnoresWords(t *testing.T) {
	in := "task-aabbccddabcdddccbbaa" // contains "task-" followed by 20+ letters or hyphens

	assert.Equal(t, in, ExtraRedact(in))
}