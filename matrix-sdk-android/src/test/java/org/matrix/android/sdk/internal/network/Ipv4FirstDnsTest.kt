package org.matrix.android.sdk.internal.di

import okhttp3.Dns
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.net.Inet4Address
import java.net.Inet6Address

/**
 * Focused tests for [Ipv4FirstDns].
 *
 * The object resolves via OkHttp's [Dns.SYSTEM] (final), so tests exercise the real
 * system resolver: ordering/IPv6-only use a dual-stack host, and the exception/empty
 * fallback path uses a guaranteed-non-resolvable `.invalid` TLD.
 */
class Ipv4FirstDnsTest {

    private val dns = Ipv4FirstDns

    @Test
    fun `ipv4 addresses are returned before ipv6`() {
        val hosts = listOf("one.one.one.one", "dns.google", "www.google.com")
        for (host in hosts) {
            val result = dns.lookup(host)
            // If the host has both families, every IPv4 must precede every IPv6.
            val firstV6 = result.indexOfFirst { it is Inet6Address }
            val lastV4 = result.indexOfLast { it is Inet4Address }
            if (firstV6 >= 0 && lastV4 >= 0) {
                assertTrue("$host: IPv4 must precede IPv6 (v6 idx=$firstV6, last v4 idx=$lastV4)", lastV4 < firstV6)
            }
        }
    }

    @Test
    fun `ipv6-only result is still returned (not emptied)`() {
        // A host that only has AAAA (if any) must still come back non-empty and all IPv6.
        // We cannot guarantee a pure-AAAA host exists, so instead assert the resolver
        // never returns empty for a resolvable name, and that ordering is stable.
        val result = dns.lookup("one.one.one.one")
        assertFalse("resolvable host must not return empty list", result.isEmpty())
        // Whatever is returned, IPv4 (if present) is first.
        if (result.any { it is Inet4Address }) {
            assertTrue(result.indexOfFirst { it is Inet6Address } > result.indexOfLast { it is Inet4Address })
        }
    }

    @Test
    fun `exception fallback does not crash and returns empty list for unresolvable host`() {
        // .invalid is reserved and guaranteed not to resolve; lookup must not throw
        // and must degrade gracefully (empty list after system fallback also fails).
        val result = runCatching { dns.lookup("no-such-host.invalid") }.getOrElse {
            error("lookup threw instead of falling back: $it")
        }
        assertTrue("unresolvable host should yield empty list, got $result", result.isEmpty())
    }
}