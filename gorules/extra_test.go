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

		assert.Equal(t, "use [REDACTED:openai_key] now", out)
		assert.NotContains(t, out, key)
	}
}


func TestExtraSkKeyIgnoresWords(t *testing.T) {
	in := "task-aabbccddabcdddccbbaa" // contains "task-" followed by 20+ letters or hyphens

	assert.Equal(t, in, ExtraRedact(in))
}


func TestExtraURLPassword(t *testing.T) {
	out := ExtraRedact("DB is postgres://admin:FakePass123@db:5432/prod")

	assert.Equal(t, "DB is postgres://admin:[REDACTED:url_password]@db:5432/prod", out)
}

func TestExtraURLPasswordIgnoresPlainURL(t *testing.T) {
	in := "https://example.com:8080/path" // a URL with a port but no password

	assert.Equal(t, in, ExtraRedact(in))
}


func TestExtraPasswordField(t *testing.T) {
	out := ExtraRedact("password: Fake#12345")

	assert.Equal(t, "password: [REDACTED:password]", out)
}


func TestExtraPasswordFieldIgnoresPolicyText(t *testing.T) {
	in := "our password policy changed" // the sentence that must not change

	assert.Equal(t, in, ExtraRedact(in))
}

func TestExtraMac(t *testing.T) {
	out := ExtraRedact("device aa:bb:cc:dd:ee:ff offline")

	assert.Equal(t, "device [REDACTED:mac] offline", out)
}

func TestExtraMacIgnoresTime(t *testing.T) {
	in := "meeting at 12:30:45"

	assert.Equal(t, in, ExtraRedact(in))
}

func TestExtraIpv6(t *testing.T) {
	out := ExtraRedact("server at fd00::1ff:fe23:4567 is down")
	
	assert.Equal(t, "server at [REDACTED:ipv6] is down", out)
}

func TestExtraIpv6IgnoresLib(t *testing.T) {
	in := "std::vector is empty"

	assert.Equal(t, in, ExtraRedact(in))
}


func TestExtraCurlUser(t *testing.T) {
	out := ExtraRedact("curl -u deploy:Fake123 http://x/health")

	assert.Equal(t, "curl -u deploy:[REDACTED:curl_password] http://x/health", out)
}

func TestExtraCurlUserIgnoresSortFlag(t *testing.T) {
	in := "sort -u file.txt"

	assert.Equal(t, in, ExtraRedact(in))
}

func TestExtraPinCVV(t *testing.T) {
	out := ExtraRedact("card cvv 952 expires")

	assert.Equal(t, "card cvv [REDACTED:pin_cvv] expires", out)
}

func TestExtraPinCVVIgnoresPinned(t *testing.T) {
	in := "we pinned the release 20241209" // "pinned" has no word boundary after "pin"

	assert.Equal(t, in, ExtraRedact(in))
}